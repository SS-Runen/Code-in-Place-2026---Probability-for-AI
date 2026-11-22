"""Test of a repeat from a fresh clone of the repository (2026-11-22).

A person who clones the repository has the files that git tracks, and no data. This test makes such a clone in a
sandbox outside the project, puts copies of the original data files of the datasets in use into it, follows the steps
of "Methods and replication guide.md" (sections 7.2, 7.3, 11.8 and 7.6) through the clone's own central script, and
deletes the sandbox at the end.

Use (the sandbox folder must not exist yet and must lie outside the project):
    python -I -B test_repeat_from_clone.py --sandbox /tmp/clone-test
    python -I -B test_repeat_from_clone.py --sandbox /tmp/clone-test --uncommitted --add test_repeat_from_clone.py --then "../../Baselines and guess methods/run_all.py"
or through the central script, from the method folder:
    python -I -B aggregate_comparison.py clone-test --sandbox /tmp/clone-test

Options:
    --uncommitted   after the clone is made, every tracked file of the project folder that differs in this working
                    folder from the last commit is copied over the clone's file, or removed there if it was removed
                    here. The clone then holds what a clone will hold once those changes are committed. Files that
                    git does not track are not copied.
    --add PATH      a file of this working folder that git does not track yet and that the next commit is to hold;
                    it is copied to the same place in the clone. May be given several times. A file of the downloads
                    folder or of the split folder is refused.
    --then PATH     a script of this working folder, for example the runner of calculations beside this method.
                    After the steps of the method, the script at the same place in the clone is started in its own
                    folder, without arguments. May be given several times.
    --training-side-only
                    no opening is logged in the clone and its test copies are not read: K7 and K8 are left out, and
                    K9 runs without the test side. For a person who has not decided to open a test set.

The steps, and what is checked:
    K1   Before the data files were copied, the clone's project folder held the files that git tracks and no other
         file, and its split folder held record files and no copies.
    K2   extract, asked for at once, stops and names the folder to rename (guide, section 7.2).
    K3   After that rename, extract builds the copies of the datasets in use, and every generated file has the
         SHA-256 that the project recorded.
    K4   verify ends without a failed check.
    K5   analysis: no script is DIFFERENT or FAILED, and the scripts not run are exactly those that read a dataset
         the clone does not hold.
    K6   final-test, while the clone's test sets are locked, stops with status 2, and the clone's log holds no opening.
    K7   The opening, in the clone's own log (see below). The project's log has the same SHA-256 before and after.
    K8   final-test prints SAME for every program of the test side.
    K9   all (without --sandbox) ends with status 0: no result differs and no file changed.
    K10  Each script named with --then ends with status 0.
    K11  After the steps, every file of the clone outside its data folders has the content it had before them, no
         file was added or removed, and no cache folder exists.
    K12  No file of the project's downloads folder and of its split folder changed during the test.

The opening in K7. Opening a test set is the student's decision. On 2026-11-22 the student permitted the opening
command to be run inside a throwaway clone for a test like this one (decision record, entry 173). This file keeps to
that: it opens only in the clone that it made itself, inside the sandbox; only the datasets in use; and only where the
working folder it is started from holds its own built copies and its log of openings holds an opening for them. In
the student's project those are the student's openings. A fresh clone of the repository holds the student's record
files, the student's log among them, and no copies: that log is no decision of the person who cloned, so there
nothing counts as opened. After a person's own build the log is that person's own. Where a dataset in use does not
count as opened, K7 and K8 are not run, the test says so, and K9 runs without the test side; the exit status is then
2. With --training-side-only they are left out at the person's wish, and that does not count as a part not run. The reason written into the clone's log says that it is a rehearsal
and no decision to open. The log of the working folder is never written to: K7 and K12 check that. The test prints PASS or FAIL and no
value of a test copy.

Warnings of a hash mismatch. The clone's central script warns, before it runs a part of the pipeline, of every file
that does not have the SHA-256 of the clone's list of hashes in force. Such a warning stops nothing and is no failed
check here either (decision record, entry 174): after the steps one line says how many such lines the clone's steps
printed. More than none means that the list of hashes in force of the tested state was not written anew after a
change ("hashes --write", once the checks have passed; it asks before it replaces the list).

This file is test code, not analysis. It copies and hashes files and reads no value of a data file. The sandbox holds
copies of original data and, after K3, copies of the split, test rows included; it is deleted at the end. What the
steps print goes to log files in the sandbox, which are read line by line; when a check fails, the last lines of its
log are printed. What is expected (the datasets in use, the scripts that need other data, the programs of the test
side) is read from the central script and the tables of the working folder this file is started from.
Git is started to read only (the state of the working folder, the lists of tracked files) and once to clone into the
sandbox; no git command of this file writes into the repository of the working folder.
Exit status: 0 every check passed; 1 a check failed; 2 nothing failed, and a part was not run or the test could not start.
Memory: files are copied and hashed by streaming; a state of files holds at most disk_state.MAX_FILES entries; a list
of paths that git prints is refused above MAX_LIST_BYTES.
"""
from __future__ import annotations

import argparse
import collections
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
METHOD = HERE.parent                       # the folder of this analysis method
PROJECT = METHOD.parent                    # the folder that holds "Data downloads"
sys.path.insert(0, str(METHOD))
import aggregate_comparison as ac          # the central script: its tables and pure functions; it also puts this folder and the replication tools on the import path
import disk_state as ds
import replication_check as rc

RECORDS_NAME = "Data splits (project records)"
REASON = ("rehearsal in a throwaway clone by test_repeat_from_clone.py (decision record, entry 173); no decision to open: "
          "the opening it rests on is in the log of the folder the test was started from")
TIMEOUT_SECONDS = 3600
MAX_LIST_BYTES = 4_000_000
LOG_TAIL = 15


def inside(path: Path, folder: Path) -> bool:
    """True if path is folder or lies in it. Pure: compares two absolute paths and touches no file."""
    return path == folder or folder in path.parents


def status_paths(listing: str) -> list[str]:
    """The paths that "git status --porcelain=v1 -z" names, in its order. Pure.

    listing: git's text; every field ends with a NUL character. An entry is two letters of state, a space and a path.
    The entry of a renamed or copied file is followed by one more field, the path the file had before; both are returned.
    """
    fields = [field for field in listing.split("\0") if field]
    out, i = [], 0
    while i < len(fields):
        out.append(fields[i][3:])
        if "R" in fields[i][:2] or "C" in fields[i][:2]:
            i += 1
            if i < len(fields):
                out.append(fields[i])
        i += 1
    return out


def data_files(records, datasets) -> tuple[str, ...]:
    """The original files that the given datasets were built from: the entries "source_file" of the split's records, sorted, each once. Pure."""
    return tuple(sorted({record["source_file"] for record in records if record["dataset"] in datasets and record["source_file"]}))


def without_data(scripts, datasets) -> tuple[str, ...]:
    """"folder/script" of every row of the script table that reads a dataset outside the given ones, in the table's order. Pure."""
    return tuple(f"{folder}/{script}" for folder, script, needed in scripts if not set(needed) <= set(datasets))


def exit_status(results, parts_not_run: int) -> int:
    """1 if a check failed; otherwise 2 if a part was not run or no check was made; otherwise 0. Pure."""
    results = tuple(results)
    return 1 if not all(results) else 2 if parts_not_run or not results else 0


def test_side_plan(datasets, opened, training_side_only: bool) -> tuple[str, tuple[str, ...]]:
    """What happens to the opening and the run on the test copies (K7 and K8), and the datasets in use that are locked. Pure.

    datasets: the datasets in use. opened: the datasets that count as opened in the working folder (see own_openings).
    Returns ("left out", locked) if the person asked for the training side only; otherwise ("not run", locked) if a
    dataset in use is locked; otherwise ("run", ()).
    """
    locked = tuple(dataset for dataset in datasets if dataset not in opened)
    return ("left out" if training_side_only else "not run" if locked else "run"), locked


def own_openings(split_state: str, logged) -> set[str]:
    """The datasets that count as opened in the working folder. Pure.

    split_state: the state of its split folder, as disk_state.split_state gives it. logged: the datasets its log of openings names.
    The log counts only if the folder holds built copies ("copies present"): then it is the log of that build. Record files
    without copies are the project's records in a fresh clone, and their log is not an opening of the person who cloned.
    """
    return set(logged) if split_state == "copies present" else set()


def git_read(arguments: list[str], folder: Path) -> tuple[int, str]:
    """(exit status, printed text) of a git command that only reads. --no-optional-locks keeps git from writing its index file anew on the way."""
    with subprocess.Popen(["git", "--no-optional-locks", "-C", str(folder), *arguments], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        printed = process.stdout.read(MAX_LIST_BYTES + 1)          # never more than this is held, whatever git prints
        if len(printed) > MAX_LIST_BYTES:
            process.kill()
            raise SystemExit(f"STOP: git printed more than {MAX_LIST_BYTES} bytes for {arguments[0]}")
        status = process.wait(timeout=TIMEOUT_SECONDS)
    return status, printed.decode("utf-8", errors="surrogateescape")


def run(arguments: list[str], cwd: Path, log: Path) -> int:
    """Run a Python script in a new process (-I -B); what it prints goes to the file log. Returns the exit status.

    The program gets no input (since 2026-11-22; decision record, entry 176): a confirmation that it asks for counts as denied at once, and nothing waits for a person who could not see the question.
    """
    with open(log, "wb") as fh:
        return subprocess.run([sys.executable, "-I", "-B", *arguments], cwd=cwd, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT, timeout=TIMEOUT_SECONDS).returncode


def lines_starting(log: Path, starts: tuple[str, ...] | str) -> list[str]:
    """The lines of a log that begin with one of the given texts."""
    with open(log, encoding="utf-8", errors="replace") as fh:
        return [line.rstrip("\n") for line in fh if line.startswith(starts)]


def last_lines(log: Path, count: int) -> list[str]:
    """The last count lines of a log, read line by line."""
    with open(log, encoding="utf-8", errors="replace") as fh:
        return [line.rstrip("\n") for line in collections.deque(fh, maxlen=count)]


def copy_to(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def files_of(folder: Path) -> set[str]:
    """Every file under a folder, as a path from that folder with forward slashes."""
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}


def state_of(project: Path, method_name: str) -> dict[str, tuple[int, str]]:
    """{path from the project folder: (bytes, SHA-256)} of every file of a project folder outside its data folders.

    Left out: the downloads folder, every folder of the method whose name begins with "Data splits", and cache folders.
    """
    out = {}
    for p in project.rglob("*"):
        parts = p.relative_to(project).parts
        if not p.is_file() or "__pycache__" in parts or parts[0] == "Data downloads" or (parts[0] == method_name and len(parts) > 1 and parts[1].startswith("Data splits")):
            continue
        if len(out) >= ds.MAX_FILES:
            raise SystemExit(f"STOP: more than {ds.MAX_FILES} files in the clone")
        out["/".join(parts)] = (p.stat().st_size, ds.sha256_file(p))
    return out


def cache_folders(root: Path) -> int:
    return sum(1 for p in root.rglob("__pycache__") if p.is_dir())


def report(ok: bool, test: str, claim: str, numbers: str, log: Path | None = None) -> bool:
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)
    if not ok and log is not None and log.is_file():
        for line in last_lines(log, LOG_TAIL):
            print(f"    log | {line}", flush=True)
    return bool(ok)


def main() -> int:
    ap = argparse.ArgumentParser(description="Test of a repeat from a fresh clone of the repository, in a sandbox.")
    ap.add_argument("--sandbox", type=Path, required=True)
    ap.add_argument("--uncommitted", action="store_true")
    ap.add_argument("--add", type=Path, action="append", default=[])
    ap.add_argument("--then", type=Path, action="append", default=[])
    ap.add_argument("--training-side-only", action="store_true")
    a = ap.parse_args()
    sandbox = a.sandbox.resolve()
    if sandbox.exists():
        raise SystemExit("STOP: the sandbox folder exists already; name a folder that does not exist")
    if not ac.outside_project(sandbox):
        raise SystemExit("STOP: the sandbox must lie outside the project")

    # what the test needs before it starts; each lack ends it with status 2, before anything is written
    status, text = git_read(["rev-parse", "--show-toplevel"], METHOD) if shutil.which("git") else (1, "")
    top = Path(text.strip()).resolve() if status == 0 and text.strip() else None
    if top is None or not inside(PROJECT, top):
        print("decision | not run | git was not found, or this folder is not part of a git repository; the test clones the repository that holds this folder")
        return 2
    datasets = ac.scope(rc.SCRIPTS, ac.GROUPS[ac.RESULT_CHAIN])
    sources = data_files(ds.read_records(ac.SPLITS), datasets)
    absent = [rel for rel in sources if not (ac.DOWNLOADS / rel).is_file()]
    if not sources or absent:
        print(f"decision | not run | the test copies the original files of the datasets in use from the downloads folder | datasets in use={len(datasets)}: {', '.join(datasets)} | "
              f"original files in the split's records={len(sources)} | absent in the downloads folder={len(absent)}" + (f" first={absent[0]}" if absent else ""))
        return 2
    added, then = [p.resolve() for p in a.add], [p.resolve() for p in a.then]
    refused = ([p for p in added if not p.is_file() or not inside(p, PROJECT) or inside(p, ac.DOWNLOADS) or inside(p, ac.SPLITS)]
               + [p for p in then if not p.is_file() or not inside(p, PROJECT) or p.suffix != ".py"])
    if refused:
        print(f"decision | not run | --add names a file of the project folder outside its downloads and split folders, --then a Python script of the project folder | refused={len(refused)} first={refused[0]}")
        return 2
    own_state = ds.split_state(ac.SPLITS)
    plan, locked = test_side_plan(datasets, own_openings(own_state, ds.opened_datasets(ac.SPLITS)), a.training_side_only)
    project_log = ac.SPLITS / "test_set_opening_log.csv"

    project_rel = PROJECT.relative_to(top)
    clone, logs = sandbox / "repository", sandbox / "logs"
    c_project = clone / project_rel
    c_method = c_project / METHOD.name
    two = ",".join(datasets)
    results, not_run = [], 0
    project_data_before = ds.fingerprint(ac.DATA_ROOTS)
    try:
        logs.mkdir(parents=True)
        cloned = subprocess.run(["git", "clone", "--quiet", "--no-hardlinks", "--", str(top), str(clone)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=TIMEOUT_SECONDS).returncode
        if cloned != 0 or not c_method.is_dir():
            print(f"decision | not run | git could not clone the repository into the sandbox | exit status={cloned}")
            return 2
        commit = git_read(["rev-parse", "HEAD"], clone)[1].strip()
        tracked = {path for path in git_read(["ls-files", "-z", "--", project_rel.as_posix()], clone)[1].split("\0") if path}
        on_disk = {(project_rel / rel).as_posix() for rel in files_of(c_project)}
        split_state = ds.split_state(c_method / "Data splits")

        # the working folder's changes, the files named with --add, and the data
        copied_over, removed = [], []
        if a.uncommitted:
            for rel in status_paths(git_read(["status", "--porcelain=v1", "-z", "--untracked-files=no", "--", project_rel.as_posix()], top)[1]):
                if (top / rel).is_file():
                    copy_to(top / rel, clone / rel)
                    copied_over.append(rel)
                elif (clone / rel).is_file():
                    (clone / rel).unlink()
                    removed.append(rel)
        for p in added:
            copy_to(p, clone / p.relative_to(top))
        for rel in sources:
            copy_to(ac.DOWNLOADS / rel, c_project / "Data downloads" / rel)
        print(f"clone | commit={commit} | tracked files of the project folder={len(tracked)} | uncommitted changes of the working folder: copied over={len(copied_over)} removed={len(removed)} | files added by name={len(added)}")
        for label, paths in (("copied over", copied_over), ("removed", removed), ("added by name", [p.relative_to(top).as_posix() for p in added])):
            for rel in paths:
                print(f"    {label} | {rel}")
        print(f"data | datasets in use={len(datasets)}: {', '.join(datasets)} | original files copied into the clone={len(sources)} bytes={sum((ac.DOWNLOADS / rel).stat().st_size for rel in sources)}", flush=True)

        results.append(report(on_disk == tracked and split_state == "records only", "K1",
                              "before the data files were copied, the clone's project folder held the files that git tracks and no other file, and its split folder held record files and no copies",
                              f"files in the clone's project folder={len(on_disk)} tracked={len(tracked)} only on disk={len(on_disk - tracked)} only tracked={len(tracked - on_disk)} split folder: {split_state}"))
        central = lambda arguments, log: run(["aggregate_comparison.py", *arguments], c_method, logs / log)
        before = state_of(c_project, METHOD.name)

        # K2 a newcomer who asks for the extraction at once is told what to do
        s = central(["extract", "--only", two], "k2.txt")
        stops = lines_starting(logs / "k2.txt", "decision | stop")
        results.append(report(s == 2 and len(stops) == 1 and RECORDS_NAME in stops[0], "K2", "extraction, asked for at once, starts nothing and names the folder that has to be renamed", f"exit status={s} lines that stop={len(stops)}", logs / "k2.txt"))

        # K3 the build, after the rename that section 7.2 of the guide asks for
        (c_method / "Data splits").rename(c_method / RECORDS_NAME)
        s = central(["extract", "--only", two], "k3.txt")
        results.append(report(s == 0 and lines_starting(logs / "k3.txt", "decision |") == ["decision | build | no copies and no records exist in the split folder"] and lines_starting(logs / "k3.txt", "result |") == ["result | SAME"], "K3",
                              "after the rename, extraction builds the copies of the datasets in use, and every generated file has the SHA-256 the project recorded",
                              f"exit status={s} | {(lines_starting(logs / 'k3.txt', 'generated files, hashed again') or ['no line'])[0]}", logs / "k3.txt"))

        # K4 verify
        s = central(["verify"], "k4.txt")
        results.append(report(s == 0, "K4", "verify ends without a failed check", f"exit status={s} | {(lines_starting(logs / 'k4.txt', 'checks |') or ['no line'])[-1]}", logs / "k4.txt"))

        # K5 the analysis scripts against their saved outputs
        s = central(["analysis"], "k5.txt")
        total = (lines_starting(logs / "k5.txt", "scripts |") or ["no line"])[-1]
        skipped = [line.split(" | ")[1] for line in lines_starting(logs / "k5.txt", "NOT RUN |")]
        expected = list(without_data(rc.SCRIPTS, datasets))
        results.append(report(s == 0 and "different=0" in total and "failed=0" in total and skipped == expected, "K5",
                              "no analysis script is DIFFERENT or FAILED, and the scripts not run are exactly those that read a dataset the clone does not hold",
                              f"exit status={s} scripts not run={len(skipped)} expected not run={len(expected)} | {total}", logs / "k5.txt"))

        # K6 the test side while the clone's test sets are locked
        s = central(["final-test"], "k6.txt")
        in_clone = ds.opened_datasets(c_method / "Data splits")
        results.append(report(s == 2 and in_clone == [], "K6", "while the clone's test sets are locked, the run on the test copies stops with status 2 and the clone's log holds no opening", f"exit status={s} openings in the clone's log={len(in_clone)}", logs / "k6.txt"))

        # K7 and K8 the opening in the clone's own log, and the run on the clone's test copies
        if plan == "run":
            if not (inside(c_method, sandbox) and ac.outside_project(c_method)):
                raise SystemExit("STOP: the folder in which the opening would be logged is not inside the sandbox")
            log_before = ds.sha256_file(project_log)
            states = [central(["open-test-set", "--student-decision", "--dataset", dataset, "--reason", REASON], f"k7 {dataset}.txt") for dataset in datasets]
            in_clone = ds.opened_datasets(c_method / "Data splits")
            log_same = ds.sha256_file(project_log) == log_before
            results.append(report(all(state == 0 for state in states) and in_clone == list(datasets) and log_same, "K7",
                                  "the opening is logged in the clone's own log, once for each dataset in use, and the log of the project has the same SHA-256 before and after",
                                  f"exit status={states} openings in the clone's log={len(in_clone)} log of the project unchanged={log_same}", logs / f"k7 {datasets[-1]}.txt"))
            for line in lines_starting(c_method / "Data splits" / "test_set_opening_log.csv", tuple("0123456789")):
                print(f"    logged in the clone | {line}")
            s = central(["final-test"], "k8.txt")
            same, different = lines_starting(logs / "k8.txt", "SAME |"), lines_starting(logs / "k8.txt", "DIFFERENT |")
            results.append(report(s == 0 and len(same) == len(ac.TEST_SIDE) and not different, "K8", "the run on the clone's test copies prints the saved outputs of the test side again, for every program of the test side",
                                  f"exit status={s} programs of the test side={len(ac.TEST_SIDE)} SAME={len(same)} DIFFERENT={len(different)}", logs / "k8.txt"))
        elif plan == "left out":
            print("left out | K7 and K8 | --training-side-only was given: no opening is logged in the clone and its test copies are not read", flush=True)
        else:
            not_run += 1
            print(f"not run | K7 and K8 | the test opens in its clone only what is opened in the log of the own build of the folder it was started from | split folder there: {own_state} | "
                  f"datasets in use that do not count as opened there={len(locked)}: {', '.join(locked)} | --training-side-only leaves these two steps out", flush=True)

        # K9 everything in one command
        s = central(["all"], "k9.txt")
        results.append(report(s == 0 and lines_starting(logs / "k9.txt", "all | exit status") == ["all | exit status status=0 idempotence=0"] and lines_starting(logs / "k9.txt", "idempotence |") == ["idempotence | no result differs and no file changed"], "K9",
                              "'all' ends with status 0 in the clone: verify, a second build, every script twice and, where the clone's test sets were opened, the test side twice; no result differs and no file changed",
                              f"exit status={s} | {(lines_starting(logs / 'k9.txt', 'fingerprints |') or ['no line'])[-1]}", logs / "k9.txt"))

        # K10 further runners named by the person who started the test
        for number, p in enumerate(then, start=1):
            target = clone / p.relative_to(top)
            log = logs / f"k10 {number}.txt"
            s = run([target.name], target.parent, log) if target.is_file() else -1
            results.append(report(s == 0, f"K10.{number}", f"the script named with --then ends with status 0 in the clone: {p.relative_to(PROJECT).as_posix()}",
                                  f"exit status={s} | " + ((lines_starting(log, 'result |') or ['no line that begins with result'])[-1] if log.is_file() else "the clone holds no such file"), log))
        if not then:
            print("not asked for | K10 | no script was named with --then", flush=True)

        # warnings of a hash mismatch in what the clone's steps printed: an incident that is reported; it is not a check and fails nothing
        warned = [line for log in sorted(logs.glob("k*.txt")) for line in lines_starting(log, "warning | hash mismatch")]
        print(f"hash warnings | lines that begin with 'warning | hash mismatch' in what the clone's steps printed={len(warned)}"
              + (f" | the steps ran all the same; the list of hashes in force of the tested state does not match its files | first: {warned[0]}" if warned else ""), flush=True)

        # K11 the runs changed no file of the clone outside its data folders
        after = state_of(c_project, METHOD.name)
        new, gone, changed = ds.compare_fingerprints(before, after)
        caches = cache_folders(c_project)
        results.append(report(not (new or gone or changed) and caches == 0, "K11", "after the steps, every file of the clone outside its data folders has the content it had before them, none was added or removed, and no cache folder exists",
                              f"files before={len(before)} after={len(after)} new={len(new)} gone={len(gone)} other content={len(changed)} cache folders={caches}" + "".join(f" | {label}: {keys[0]}" for label, keys in (("first new", new), ("first gone", gone), ("first with other content", changed)) if keys)))

        # K12 the project's own data and records
        project_data_after = ds.fingerprint(ac.DATA_ROOTS)
        new, gone, changed = ds.compare_fingerprints(project_data_before, project_data_after)
        results.append(report(not (new or gone or changed), "K12", "no file of the project's downloads folder and of its split folder, the log of openings among them, changed during the test",
                              f"files before={len(project_data_before)} after={len(project_data_after)} new={len(new)} gone={len(gone)} other content={len(changed)}"))
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)   # the sandbox was created by this run (it did not exist before) and holds copies of original data and of the split
    print(f"tests | total={len(results)} passed={sum(results)} failed={len(results) - sum(results)} parts not run={not_run} | sandbox deleted={not sandbox.exists()}")
    return exit_status(results, not_run)


if __name__ == "__main__":
    sys.exit(main())
