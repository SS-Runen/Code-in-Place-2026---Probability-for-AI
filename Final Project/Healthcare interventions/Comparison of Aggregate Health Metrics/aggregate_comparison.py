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
    python -I -B aggregate_comparison.py hashes               the files of code and of results against the list of hashes in force
    python -I -B aggregate_comparison.py hashes --write               write that list anew from the files as they are, after the checks have passed (it asks before it replaces a list with other content)
    python -I -B aggregate_comparison.py all
    python -I -B aggregate_comparison.py final-test           the test side (only after the student's opening): the accepted rule, the checks of the test side and the group summaries behind each difference, compared with their saved outputs
    python -I -B aggregate_comparison.py final-test --write   the same, and what the programs print is saved as their saved outputs of the test side (it asks before it replaces one with other content)
    python -I -B aggregate_comparison.py clone-test --sandbox /tmp/clone-test     a repeat in a fresh clone of the repository, as committed
    python -I -B aggregate_comparison.py clone-test --sandbox /tmp/clone-test --uncommitted --add "Central script/a new file.py" --then "../Baselines and guess methods/run_all.py"
    python -I -B aggregate_comparison.py clone-test --sandbox /tmp/clone-test --training-side-only     the same repeat without an opening and without the test side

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
is locked. It runs the programs of the table TEST_SIDE on the test copies: the accepted rule, then the checks of the
test side, then the two group summaries behind each difference (the third was added on 2026-11-23 at the student's decision
of entry 198 of the decision record: "Yes, calculate"; it sets no rule and changes no result). With --write their printed text is saved beside them (a saved output with other content is replaced only
after the person's yes; the text of a program that ended with a status other than 0 is not saved); without it the text is compared with the saved
output and SAME or DIFFERENT is printed (the lines that name the time and reason of an opening are left out of the
comparison, because they differ for another person's opening). "idempotence" repeats that run and comparison after
its other parts, but only when the test sets of the datasets in use are opened and the saved outputs exist (added
2026-11-22: the idempotence checks cover the data the results use, and from the opening on that includes the test
copies). No other segment reads a value of a test copy ("verify", "fingerprint" and the fingerprints of
"idempotence" hash the files).

The tests of the pipeline ("pipeline-tests") need every dataset of the pipeline's table, as downloaded files and as
copies: two of the three tools copy four small datasets into the sandbox and damage them there, and the third compares
the numbers of the pipeline's documents for all datasets. Where a dataset is absent the segment starts nothing and says
so in one line (added 2026-11-22, after a repeat from a fresh clone that held the two datasets in use: there the three
tools had stopped with a Python error). In "all", a part that differed or failed decides the exit status also when
another part was not run.

A hash mismatch warns and stops nothing (added 2026-11-22 at the student's order of entry 174 of the decision record:
"Treat hash mismatches as incidents that should trigger a warning. You may require user input to confirm whether the
pipeline should continue or not, but do not treat hash mismatches as unconditional blockers against running any
function of the research pipeline or the whole pipeline."). The list "Central script/records/hashes in force.sha256"
holds the SHA-256 of this method's files of code and of results, as they were when the list was last written; "hashes"
compares the files with it, and "hashes --write" writes it anew, which is done after a change once the checks have
passed. Before a segment that runs a part of the pipeline (the table WARNED), the files are compared with the list, and
for each file with another SHA-256 one line that begins with "warning | hash mismatch" is printed. Then the segment
runs as it would have. No segment reads the list to decide whether it runs, and the warning does not change an exit
status. With no list, or no difference, nothing is printed. Where the comparison itself cannot be made (a list that cannot
be read as text, or that is beyond the limits), one warning line says so, and the segment runs all the same. One place asks for the person's confirmation: the build of
the copies, where an ORIGINAL file does not have its recorded SHA-256. It prints the warning and asks; it builds only
after the answer yes. After a no, or where no answer can be read, the build ends with status 2 and has written nothing,
and every other part still runs. The build is started by "extract", "idempotence" and "all" with this program's own
input and output, so its question appears where this program was started. After a build that wrote nothing, nothing is
compared with the recorded hashes (one line says so). The record of the original files' hashes that "extract" had written a moment
before stays in the split folder: no program of this method deletes a file on its own (the student's decision of 2026-11-23, decision
record, entry 186: "Do not automatically delete."). A split folder that holds nothing but that record is not taken for the project's
records: the next "extract" compares the original files with it and lets the build go on.

The file checks cover the analysis steps and not commentary (added 2026-11-22 at the student's order of entry 181 of the
decision record: "The file checks should only apply to analysis steps, not to metadata or commentary."). The list of hashes in force holds
the programs, the tables, the saved outputs and the documents that a script writes. It does not hold the documents under
the monitored folders that no program writes (they are edited directly, by the student or by the AI): the table COMMENTARY
names them, "hashes" prints their names in one line, and a change of one of them gives no warning. The student chose this
reading in entry 182, which also keeps the programs of the data pipeline, of the central script and of the tests, with
their saved outputs, in the list. Two other comparisons of SHA-256 values leave these documents out as well, since 2026-11-23 (the student's
order of entry 186: "The hash checks should always skip them."): the fingerprints of "idempotence" (every other file of the method folder)
and the question about a script's tables (every other file of the script's folder). So a script that changed such a document would not be
reported by this program. The numbers written in "Data pipeline/README.md" are still
compared with the generated files by "Data pipeline/check_readme_numbers.py", which "pipeline-tests" starts.
The list is written last (the student's order of entry 183:
"Make sure to finalize file edits or states and finish the "final state", including checks and bug fixes, of all function
throughout the whole research and analysis steps (baselines, main research question answers, ad hoc calculations, etc.) before locking in any hases."):
first every edit of a listed file is finished, then every check of every part passes on those final files, then "hashes --write".

A confirmation is a typed answer, and earlier output is overwritten only after a yes (added 2026-11-22 at the student's
order of entry 176 of the decision record: "Keep confirmation. Also, request confirmation in case of actions that would
overwrite previous output. Confirmation means the user must enter input to approve or deny an action."). The question
and its rules are in "Data pipeline/confirmation.py": yes approves, no denies; where no input can be read the answer
counts as no and the program does not wait; no option answers a question ahead. To overwrite means: a file of earlier
output gets other content, or is gone. Writing the same content again is not counted. Where this file asks:
    - "hashes --write", "fingerprint --write" and "final-test --write": before a list, a record or a saved output that
      exists with other content is replaced. After a no the file is as it was and the exit status is 2.
    - "analysis", "idempotence" and "all": each analysis script writes its own tables anew when it runs. Before a script
      is started, a copy of the files of its folder is kept outside the project. Where the run has given an earlier file
      other content, the files are named and the person is asked: on yes the new content stays, on no the earlier
      content is put back. So the script writes first and a no undoes it. The scripts themselves are not changed for
      this, and a script that is started by hand, without this file, replaces its tables without a question.
The build of the copies needs no such question: it creates files and never replaces one. A denied question stops the
one action it was about and nothing else.
With every question the files it is about are described by what the code compares (added 2026-11-22 at the student's order
of entry 177: "Make sure that the checks include the aforementioned summaries of the files, like file hashes, column counts,
or the information the code uses to check for sameness."). Lines that begin with "confirmation context" come before the
question: for a file that would be replaced, the file as it is and the content that would be written (bytes, lines, columns,
date, SHA-256) and the first line in which they differ; for a script's tables, each file before the run and now; before a
list of hashes or the record of data files is written anew, also the files that differ from it, each with its listed or
recorded SHA-256 and its SHA-256 now; at the build, each original file that differs, with its recorded SHA-256, its SHA-256
now, its size, its date, and its rows and columns as they are now.

The repeat from a fresh clone ("clone-test", added 2026-11-22 at the student's order of entry 173 of the decision
record): what a person can check who clones the repository and has the data files of the datasets in use. The tool
"Central script/test_repeat_from_clone.py" clones the repository into a sandbox outside the project, copies those data
files into the clone, follows the steps of the guide through the clone's own central script, and deletes the sandbox.
It holds an opening of its own, in the clone's log and nowhere else, and only for datasets that are opened in the
log of this folder's own build (in the student's project: the student's openings; in a fresh clone, which holds the
student's records and no copies, nothing counts as opened); the student permitted that for a throwaway clone. --uncommitted copies the working folder's
changes of tracked files over the clone, --add names a new file that the next commit is to hold, --then names a
script that is started in the clone after the steps, and --training-side-only leaves the opening and the run on the
clone's test copies out. The segment is not a part of "all": it tests the repository, it runs "all" itself inside the
clone, and it needs git.
"""
from __future__ import annotations

import argparse
import importlib.util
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
HASHES = HELPERS / "records" / "hashes in force.sha256"                             # the list of hashes in force of this method's files of code and of results
sys.path[:0] = [str(HELPERS), str(TOOLS)]
import disk_state as ds            # descriptions and fingerprints of what is on disk
import replication_check as rc     # the table of analysis scripts, and the function that runs one and compares

# Commentary: the documents under the monitored folders that no program writes; they are edited directly, by the student or by the AI. The student's order of 2026-11-22 (decision record, entries 181 and 182):
# "The file checks should only apply to analysis steps, not to metadata or commentary." A document that a script of the analysis writes is a result and stays monitored.
# The table itself is in the helper (disk_state.COMMENTARY), so that the runner of the side calculations reads the same one. The unit test T25 checks that these four are all the documents under the monitored folders which no program writes.
COMMENTARY = ds.COMMENTARY
MONITORED_FOLDERS, MONITORED_FILES, NOT_MONITORED = ("Analysis", "Data pipeline", "Central script"), ("aggregate_comparison.py",), ("Central script/records",) + COMMENTARY
WARNED = ("verify", "extract", "pipeline-tests", "analysis", "idempotence", "all", "final-test", "clone-test")   # the segments that run a part of the pipeline: a hash mismatch is warned of before they start
HASHES_HEADING = (
    'Hashes in force of the method "Comparison of Aggregate Health Metrics": SHA-256 of its files of code and of results, as they were when this list was last written.',
    "Written by:  python -I -B aggregate_comparison.py hashes --write   (decision record, entries 173 to 178). Where this list exists with other content, that command asks before it replaces it.",
    'The student\'s orders of 2026-11-22: "Once the pipeline has no detectable errors, you may treat the hashes of the tracked files you monitor using hashes as the authoritative or preferred hashes."',
    'And: "Treat hash mismatches as incidents that should trigger a warning. You may require user input to confirm whether the pipeline should continue or not, but do not treat hash mismatches as unconditional blockers against running any function of the research pipeline or the whole pipeline."',
    "So this list stops nothing. When the central script starts a part of the pipeline and a file below has another SHA-256, it prints a warning that names the file, and the run goes on.",
    "The list is written anew after a change, as the last step: first every edit of a listed file is finished, then every check of every part passes on those final files (the student's order of 2026-11-22, decision record, entry 183; Methods and replication guide.md, section 7.6).",
    "It holds no date: written twice from unchanged files it has the same bytes.",
    "Listed: every file under Analysis, Data pipeline and Central script, and aggregate_comparison.py; without Central script/records, where this list lies, and without the documents that the next line names. Paths are written from the method folder.",
    'Not listed, by the student\'s order of 2026-11-22 ("The file checks should only apply to analysis steps, not to metadata or commentary."; decision record, entries 181 and 182): the documents that no program writes, which are edited directly: ' + "; ".join(COMMENTARY) + ".",
    "A change of one of those documents gives no warning. A document that a script writes is a result and is listed.",
    "What the files were before the test sets were opened is recorded in another list, outside this folder, which is never changed (README.md of the project folder names it).",
    'To compare without the central script, from the method folder:  sha256sum -c "Central script/records/hashes in force.sha256"',
)
DATA_ROOTS = {"Data downloads": DOWNLOADS, "Data splits": SPLITS}                 # the data files: originals and everything the build generated
ALL_ROOTS = {"Data downloads": DOWNLOADS, "method folder": HERE}                  # every file the method reads or writes
NOT_FINGERPRINTED = tuple(("method folder", name) for name in COMMENTARY)        # the commentary is left out of the comparison of all files before and after a part (decision record, entry 186: "The hash checks should always skip them.")


def module_at(path: Path, name: str):
    """A file of this method that holds no data class, loaded by its path as a module. The import path and the list of loaded modules are left as they are."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


confirmation = module_at(PIPELINE / "confirmation.py", "confirmation")   # the question that the person answers by typing, and the guards against overwriting earlier output

# What "final-test" runs on the test copies, in this order: (folder, script, name of its saved output of the test side). Each is started with "--side test".
TEST_SIDE = ((TEST_RULE, "apply_test_rule.py", "apply_test_rule test side output.txt"),
             (ANALYSIS / "31 Checks on the test side", "test_side_checks.py", "test_side_checks test side output.txt"),
             (ANALYSIS / "32 Group summaries of both copies", "group_summaries.py", "group_summaries test side output.txt"))   # the third compares its differences with the saved output of the first, so it stands after it
OPENING_LINE = "opening logged |"          # a line of a test-side output that names the time and the reason of an opening; left out when two outputs are compared
MAX_PRINTED = 5_000_000                    # characters of a program's printed text that are read into memory (the saved outputs of the test side hold a few thousand)

WRITTEN = {"created": "written", "unchanged": "unchanged, nothing written (it holds this content already)", "replaced": "written anew after the person's yes", "denied": "NOT written (the person said no, or no answer could be read); it is as it was"}
SAVED = {"created": "saved", "unchanged": "saved output unchanged (it holds this text already)", "replaced": "saved anew after the person's yes", "denied": "NOT saved (the person said no, or no answer could be read); the saved output is as it was"}

GROUPS = {"adopted": ("22", "27", "28"),   # the chain behind the present results: reference results, lines at 5%, program for the test rule
          "functions": ("30",)}            # the idempotence checks of the functions behind the results
RESULT_CHAIN = "adopted"                   # the datasets that this chain reads are the datasets in use: the scope of the idempotence checks of the data pipeline


def run(arguments: list[str], folder: Path) -> int:
    """Start a script of this method in its own folder, in a new Python process (-I -B). Returns its exit status."""
    sys.stdout.flush()
    return subprocess.run([sys.executable, "-I", "-B", *arguments], cwd=folder).returncode


def run_captured(arguments: list[str], folder: Path) -> tuple[int, str]:
    """Start a script like run() and return (exit status, printed text). Used for the test-side programs, whose text is a few hundred lines.

    The text goes to a temporary file, of which at most MAX_PRINTED characters are read into memory (since 2026-11-22; until then the whole text was held, whatever its length).
    A program that printed more is reported as failed: its status is given as 1 where it was 0, and a last line says that the text was cut.
    """
    sys.stdout.flush()
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as printed:
        status = subprocess.run([sys.executable, "-I", "-B", *arguments], cwd=folder, stdin=subprocess.DEVNULL, stdout=printed).returncode   # no input: its text is not shown while it runs, so it must not wait for an answer
        printed.seek(0)
        text = printed.read(MAX_PRINTED + 1)
    if len(text) > MAX_PRINTED:
        return status or 1, text[:MAX_PRINTED] + f"\n[the printed text was cut here: it is longer than the {MAX_PRINTED} characters that are read]\n"
    return status, text


def comparable(text: str) -> list[str]:
    """The lines of a test-side output that must come out the same in every run and for every person: all but the lines of the opening log. Pure."""
    return [line for line in text.splitlines() if not line.startswith(OPENING_LINE)]


def emit(lines) -> None:
    for line in lines:
        print(line, flush=True)


def test_side_lines():
    """One line per program of the test side: whether its saved output of the test side exists."""
    for folder, script, saved_name in TEST_SIDE:
        saved = folder / saved_name
        yield f"test side | {folder.name}/{script} --side test | saved output: " + (f"bytes={saved.stat().st_size} changed={ds.changed_at(saved)}" if saved.is_file() else "none")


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
    """Run analysis scripts with replication_check.run_one and print one line per script, in that file's form.

    Earlier output is overwritten only after the person's yes (decision record, entry 176). A script writes its own tables
    anew when it runs, so before each script a copy of the files of its folder is kept in the temporary folder. Where the
    run has given an earlier file other content, or removed it, the person is asked after the script's result line: on yes
    the new content stays, on no (and where no answer can be read) the earlier content is put back. The result line is
    not changed by the answer: such a run is DIFFERENT. A run that writes the same content again leads to no question.
    """
    counts = {"SAME": 0, "DIFFERENT": 0, "NOT RUN": 0, "FAILED": 0}
    with tempfile.TemporaryDirectory() as scratch:
        for number, (folder, script, needed) in enumerate(rows, start=1):
            def one(folder=folder, script=script, needed=needed, number=number):
                result, numbers = rc.run_one(folder, script, needed, Path(scratch), number)
                print(f"{result} | {folder}/{script} | {numbers}", flush=True)
                return result
            result, _, _ = confirmation.guarded(ANALYSIS / folder, Path(scratch) / f"{number} earlier files", f"{folder}/{script}", one, left_out=ds.left_out_under(f"Analysis/{folder}", COMMENTARY))
            counts[result] += 1
    print(f"scripts | listed={len(rows)} same={counts['SAME']} different={counts['DIFFERENT']} not run={counts['NOT RUN']} failed={counts['FAILED']}")
    return 1 if counts["DIFFERENT"] or counts["FAILED"] else 0


def hashes_now() -> dict[str, str]:
    """{path from this folder: SHA-256} of the monitored files of this method, as they are now."""
    return ds.hashes_of(HERE, MONITORED_FOLDERS, MONITORED_FILES, NOT_MONITORED)


def hash_warnings() -> int:
    """Warn of every monitored file that does not have the SHA-256 the list of hashes in force names. Returns the number of such files.

    One line per file, each beginning with "warning | hash mismatch", and one line of totals. It stops nothing and
    changes no exit status (decision record, entry 174). With no list, or no difference, it prints nothing.
    """
    listed = ds.read_hash_list(HASHES)
    if not listed:
        return 0
    now = hashes_now()
    other, absent, _ = ds.hash_incidents(listed, now)
    kept = ds.no_longer_checked(HERE, absent)   # listed files that exist and are no longer among the checked files: what is checked was changed after the list was written. They are not called absent
    for path in other:
        print(f"warning | hash mismatch | {path} | SHA-256 in the list of hashes in force begins {listed[path][:16]} | SHA-256 now begins {now[path][:16]}")
    for path in absent:
        print(f"warning | hash mismatch | {path} | named in the list of hashes in force, and {'no longer among the checked files (the file exists)' if path in kept else 'absent now'}")
    if other or absent:
        print(f"warning | hash mismatch | files with another SHA-256 than listed={len(other)} listed and absent={len(absent) - len(kept)}" + (f" listed and no longer checked={len(kept)}" if kept else "") + " | the run goes on: a hash mismatch stops nothing | "
              "'hashes' lists every difference; 'hashes --write' records the files as they are, once the checks have passed", flush=True)
    return len(other) + len(absent)


def warn_of_hash_mismatches() -> int:
    """hash_warnings(), made safe for a run: where the comparison itself cannot be made, one warning line says so and the run goes on. Returns the number of incidents.

    The comparison cannot be made where the list cannot be read as text, where the list or the folders are beyond the limits, or where a file cannot be opened.
    The list of hashes must never keep a part of the pipeline from running (decision record, entry 174). Until 2026-11-22 such a failure ended the segment before it started; a second reader of the code found that.
    """
    try:
        return hash_warnings()
    except (Exception, SystemExit) as problem:
        print(f"warning | hash mismatch | the files could not be compared with the list of hashes in force ({type(problem).__name__}: {problem}) | the run goes on: a hash mismatch stops nothing | 'hashes' says what is wrong with the list", flush=True)
        return 1


def hashes(a) -> int:
    """Compare the monitored files of this method with the list of hashes in force, or write the list anew (--write). A list that exists with other content is replaced only after the person's yes.

    The comparison ends with status 1 where a file has other content, where a listed file is gone, and where the list names a file that exists and is no longer among the checked files:
    in each of these the list is not the state of the checked files, and 'hashes --write' brings it up to date. The last case is deliberate: such a list is out of date, and the comparison says so.
    """
    now = hashes_now()
    documents = ds.left_out_files(HERE, NOT_MONITORED)   # the single files that the list leaves out by name: the commentary. They are named in one line, so that a reader of the comparison sees what it does not cover
    left_out = f"not in the file checks | documents that no program writes: the file checks apply to analysis steps, not to commentary | files={len(documents)} | {'; '.join(documents)}"
    if a.write:
        text = ds.hash_list_text(HASHES_HEADING, now)
        if HASHES.is_file():
            print(f"the list as it is | files listed={len(ds.read_hash_list(HASHES))} changed={ds.changed_at(HASHES)} | sha256 of the list {ds.sha256_file(HASHES)}")
            if not confirmation.same_content(HASHES, text.encode("utf-8")):     # a question follows: first, which files differ from the list, by what is compared
                tell = confirmation.teller()
                listed = ds.read_hash_list(HASHES)
                for line in ds.hash_incident_lines(listed, now, kept=ds.no_longer_checked(HERE, ds.hash_incidents(listed, now)[1])):
                    tell("confirmation context | the list of hashes in force | " + line)
        outcome = confirmation.write_text(HASHES, text, "the list of hashes in force")
        print(f"list {WRITTEN[outcome]} | files={len(now)} | {HASHES.relative_to(HERE)} | sha256 of the list {ds.sha256_file(HASHES)}")
        if documents:
            print(left_out)
        return 2 if outcome == "denied" else 0
    if not HASHES.is_file():
        print("decision | stop | no list of hashes in force to compare with; 'hashes --write' makes one")
        return 2
    listed = ds.read_hash_list(HASHES)
    other, absent, unlisted = ds.hash_incidents(listed, now)
    kept = ds.no_longer_checked(HERE, absent)
    print(f"hashes in force | {next(ds.hash_incident_lines(listed, now, kept=kept))} | {HASHES.relative_to(HERE)}")   # the line of totals is the one that stands before the question of 'hashes --write'
    for label, paths in (("other content", other), ("absent", [path for path in absent if path not in kept]), ("listed, and no longer among the checked files (the file exists)", kept), ("not in the list", unlisted)):
        for path in paths[:50]:
            print(f"    {label} | {path}")
    if documents:
        print(left_out)
    return 1 if other or absent else 0


def hash_list_lines(hashed: bool):
    """What 'status' says about the list of hashes in force: one line on the list itself and, with hashed=True, the line of totals that 'hashes' prints, from the files as they are now."""
    yield f"list of hashes in force | {'files listed=' + str(len(ds.read_hash_list(HASHES))) + ' changed=' + ds.changed_at(HASHES) if HASHES.is_file() else 'absent'} | {HASHES.relative_to(HERE)}"
    if hashed and HASHES.is_file():
        listed, now = ds.read_hash_list(HASHES), hashes_now()
        yield f"list of hashes in force | hashed now | {next(ds.hash_incident_lines(listed, now, kept=ds.no_longer_checked(HERE, ds.hash_incidents(listed, now)[1])))}"


def status(a) -> int:
    print(ds.software_line())
    print(f"method folder | {HERE}")
    emit(ds.originals_lines(DOWNLOADS, SPLITS, a.hash))
    emit(ds.copies_lines(SPLITS, a.hash, a.files))
    emit(ds.lock_lines(SPLITS))
    emit(test_side_lines())
    emit(ds.outputs_lines(ANALYSIS, rc.SCRIPTS, a.hash, a.files))
    print(f"record of data file characteristics | {'lines=' + str(len(ds.read_fingerprint(RECORD))) + ' changed=' + ds.changed_at(RECORD) if RECORD.is_file() else 'absent'} | {RECORD.relative_to(HERE)}")
    emit(hash_list_lines(a.hash))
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
        state = [run(["split_pipeline.py", "baseline", *place], PIPELINE), run(["split_pipeline.py", "build", *place, *only], PIPELINE)]
        if built_something(target):
            state += [run(["split_pipeline.py", "verify", *place], PIPELINE), compare_after_build(SPLITS, target)]
            print(f"rebuild | exit status baseline={state[0]} build={state[1]} verify={state[2]} comparison={state[3]}")
            print(f"note | the rebuilt folder holds copies of the data, test rows included; delete it when you are done | {target}")
        else:       # the build was not confirmed, or it stopped at a check of the original files: there is nothing to check and nothing to compare
            print(f"verify and comparison | not run | the build wrote nothing into the folder | {target}")
            print(f"rebuild | exit status baseline={state[0]} build={state[1]} verify=not run comparison=not run")
            print(f"note | the folder holds the record of the original files' hashes that this run wrote, and no copy of the data; delete it before you ask again, or name another folder | {target}")
        return max(state)
    state = ds.split_state(SPLITS)
    left_by_an_earlier_request = state == "records only" and ds.only_record_of_originals(SPLITS)   # nothing but the record of the original files' hashes: an earlier request wrote it, and its build wrote nothing
    if state == "copies present":
        print("decision | skip | copies exist and the pipeline never overwrites; 'verify' checks them, '--rebuild-into <new folder>' builds them again elsewhere and compares")
        return 0
    if state == "records only" and not left_by_an_earlier_request:
        print("decision | stop | the split folder holds the project's records and no copies. The pipeline needs an empty place: rename the folder 'Data splits' to "
              "'Data splits (project records)' and run this segment again (Methods and replication guide.md, section 7.2).")
        return 2
    if left_by_an_earlier_request:
        print("decision | build | the split folder holds nothing but the record of the original files' hashes, which an earlier request for extraction wrote before a build that wrote nothing; the original files are compared with that record, and the build goes on from it")
    else:
        print("decision | build | no copies and no records exist in the split folder")
    state = [run(["split_pipeline.py", "baseline"], PIPELINE), run(["split_pipeline.py", "build", *only], PIPELINE)]
    records = HERE / "Data splits (project records)"
    if not built_something(SPLITS):
        print(f"split folder | the build wrote nothing | the record of the original files' hashes that a request for extraction wrote stays where it is: nothing is deleted | 'extract' can be asked for again and goes on from that record | {SPLITS}")
    elif records.is_dir():
        state.append(compare_after_build(records, SPLITS))
    print("build | exit status " + " ".join(str(s) for s in state))
    return max(state)


def built_something(splits: Path) -> bool:
    """True if a build wrote into a split folder: one of the folders that a build creates is there. A build that was not confirmed, or that stopped at a check of the original files, has written nothing."""
    return ds.split_state(splits) == "copies present"


def compare_after_build(records: Path, built: Path) -> int | None:
    """Compare a build with recorded hashes (compare_split_records.py) and return that tool's exit status. Where the build wrote nothing there is nothing to compare: one line says so, the tool is not started, and None is returned."""
    if not built_something(built):
        print(f"comparison | not run | the build wrote nothing into this folder, so there is nothing to compare | {built}")
        return None
    return run(["compare_split_records.py", str(records), str(built)], TOOLS)


def pipeline_module():
    """The file "Data pipeline/split_pipeline.py", loaded by its path as a module.

    Its definitions are made; none of its commands (baseline, build, verify) is run, no data file is opened, and the
    list of loaded modules is left as it was.
    """
    name = "split_pipeline"
    spec = importlib.util.spec_from_file_location(name, PIPELINE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    absent, earlier = name not in sys.modules, sys.modules.get(name)
    sys.modules[name] = module             # the data classes of that file look their module up under this name while the file is loaded
    try:
        spec.loader.exec_module(module)
    finally:
        if absent:
            del sys.modules[name]
        else:
            sys.modules[name] = earlier
    return module


def pipeline_datasets() -> tuple[tuple[str, str], ...]:
    """(name, folder under the downloads folder) of every dataset in the table DATASETS of "Data pipeline/split_pipeline.py"."""
    return tuple((dataset.name, dataset.folder) for dataset in pipeline_module().DATASETS)


def lacking(table, downloads: Path, built) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Which datasets of the pipeline's table the tests of the pipeline would not find, each list in the table's order.

    table: (name, folder under the downloads folder) per dataset. built: the names of the datasets that have generated files in the split folder.
    Returns (names whose folder is not in the downloads folder, names that are not built). Looks only at whether folders exist; reads no file.
    """
    return tuple(name for name, folder in table if not (downloads / folder).is_dir()), tuple(name for name, _ in table if name not in built)


def combined(statuses) -> int:
    """One exit status for several parts. 1 if a part differed or failed (any status other than 0 and 2); otherwise 2 if a part decided not to run; otherwise 0. Pure."""
    statuses = tuple(statuses)
    return 1 if any(status not in (0, 2) for status in statuses) else 2 if 2 in statuses else 0


def pipeline_tests(a) -> int:
    table = pipeline_datasets()
    no_download, no_copies = lacking(table, DOWNLOADS, {record["dataset"] for record in ds.read_records(SPLITS)})
    if no_download or no_copies:
        print(f"decision | not run | the tests of the pipeline need every dataset of the pipeline's table, as downloaded files and as copies | datasets in the table={len(table)} | "
              f"downloads absent={len(no_download)}: {', '.join(no_download) or 'none'} | without copies={len(no_copies)}: {', '.join(no_copies) or 'none'} | "
              "a repeat with the datasets in use does not need these tests (Methods and replication guide.md, section 7.6)")
        return 2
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
    print(f"decision | run {len(rows)} of {len(rc.SCRIPTS)} scripts | each script writes its own tables anew; where a run gives an earlier file other content, a confirmation is asked for and a no puts the earlier content back; what a script prints is compared with the saved output and not saved")
    return run_scripts(rows)


def rebuild_and_compare(datasets: tuple[str, ...]) -> int:
    """Build the given datasets a second time in a temporary folder outside the project, compare every generated file by SHA-256 with this folder's copies, delete the folder.

    Where an original file does not have the SHA-256 that the pipeline's table holds from its download (the build's check O2), the build itself asks the person whether it goes on; it is started
    with this program's own input and output. The record of the original files in the temporary folder is written a moment before the build, so the build's comparison with that record (check O1)
    cannot differ here; a file that differs from this folder's own record is named by 'verify' and by the comparison after the build. Where the build wrote nothing, nothing is compared.
    """
    with tempfile.TemporaryDirectory(prefix="second build ") as scratch:
        target = Path(scratch).resolve() / "Data splits"
        if not outside_project(target):
            print(f"decision | stop | the temporary folder lies inside the project | {target}")
            return 2
        place = ["--splits", str(target)]
        state = [run(["split_pipeline.py", "baseline", *place], PIPELINE), run(["split_pipeline.py", "build", *place, "--only", ",".join(datasets)], PIPELINE)]
        compared = compare_after_build(SPLITS, target)
    print(f"second build | datasets={','.join(datasets)} | exit status baseline={state[0]} build={state[1]} comparison={'not run' if compared is None else compared} | temporary folder deleted={not Path(scratch).exists()}")
    return max(state + ([] if compared is None else [compared]))


def idempotence(a) -> int:
    """Run the parts of the method again; no result may differ and no file of the method and no data file may change.

    Data pipeline: verify, then a second build of the datasets in use, compared with the existing copies.
    Analysis: the chosen scripts (default: all, the function checks of step 30 among them), a.runs times.
    Test side: the programs of TEST_SIDE, a.runs times, compared with their saved outputs; only when the test sets of
    the datasets in use are opened and those saved outputs exist.
    Around every part: a fingerprint (size and SHA-256) of every file of the method folder and of the downloads, without the documents that no program writes (COMMENTARY).
    """
    rows, worst = chosen(a), 0
    datasets = scope(rc.SCRIPTS, GROUPS[RESULT_CHAIN])
    before = ds.fingerprint(ALL_ROOTS, NOT_FINGERPRINTED)
    print(f"fingerprint before | files={len(before)} | documents that no program writes, left out={len(ds.left_out_files(HERE, COMMENTARY))}")
    print(f"datasets in use (read by the chain '{RESULT_CHAIN}') | {len(datasets)} | {', '.join(datasets)}")

    def unchanged(label: str) -> int:
        after = ds.fingerprint(ALL_ROOTS, NOT_FINGERPRINTED)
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
    opened = set(ds.opened_datasets(SPLITS))
    if not all(dataset in opened for dataset in datasets):
        print("test side | not run | a test set of the datasets in use is locked, so no result uses a test copy")
    elif not all((folder / saved_name).is_file() for folder, _, saved_name in TEST_SIDE):
        print("test side | not run | the test sets are opened but the test side has no saved output yet; 'final-test --write' saves one")
    else:
        for i in range(1, a.runs + 1):
            worst = max(worst, test_side(False, False), unchanged(f"after run {i} of {a.runs} on the test copies"))
    print("idempotence | " + ("no result differs and no file changed" if worst == 0 else "A RESULT DIFFERS OR A FILE CHANGED"))
    return worst


def fingerprint(a) -> int:
    """Write (--write) or compare (default) the record of the data files: path, bytes, SHA-256, rows and columns."""
    now = ds.fingerprint(DATA_ROOTS)
    if a.write:
        text = ds.fingerprint_text(now, "Data splits", SPLITS)
        if RECORD.is_file():
            print(f"the record as it is | lines={len(ds.read_fingerprint(RECORD))} changed={ds.changed_at(RECORD)}")
            if not confirmation.same_content(RECORD, text.encode("utf-8")):     # a question follows: first, which data files differ from the record, by what is compared
                tell = confirmation.teller()
                for line in ds.fingerprint_incident_lines(ds.read_fingerprint(RECORD), now):
                    tell("confirmation context | the record of data file characteristics | " + line)
        outcome = confirmation.write_text(RECORD, text, "the record of data file characteristics")
        print(f"record {WRITTEN[outcome]} | lines={len(now)} | {RECORD.relative_to(HERE)}")
        return 2 if outcome == "denied" else 0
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


def test_side(write: bool, show: bool) -> int:
    """Run the programs of TEST_SIDE on the test copies; save what they print (write) or compare it with the saved outputs.

    show: print the programs' own text as well as the result lines. While a test set is locked the first program stops
    with status 2 without reading a test copy, and nothing is saved or compared. A saved output that exists with other
    content is replaced only after the person's yes; after a no it is as it was. Exit status: the worst of the programs'
    own, 1 for a text that differs from the saved one, and 2 where a saved output was not replaced because the person said no.
    With write, the text of a program that ended with a status other than 0 is saved where no saved output exists, because nothing is overwritten by it; the line gives the status.
    Where a saved output exists with other text, such a text does not replace it, and nothing is asked (the student's decision of 2026-11-23, decision record, entry 186:
    "If the text is purely informational and does not overwrite anything, save it anyway.").
    """
    worst = 0
    for folder, script, saved_name in TEST_SIDE:
        status, text = run_captured([script, "--side", "test"], folder)
        if show or status == 2:
            print(text, end="", flush=True)
        if status == 2:
            return 2
        saved, label = folder / saved_name, f"{folder.name}/{script} --side test"
        if write and status != 0 and saved.is_file() and not confirmation.same_content(saved, text.encode("utf-8")):
            print(f"NOT saved (the program ended with exit status {status}, and a saved output exists with other text; the text of a run that ended with an error replaces no saved output) | {label} | exit status={status} | {saved.relative_to(HERE)}", flush=True)
        elif write:        # also the text of a program that ended with an error, where no saved output exists: nothing is overwritten by it, and the line gives the exit status (decision record, entry 186)
            outcome = confirmation.write_text(saved, text, f"the saved output of the test side of {label}")
            print(f"{SAVED[outcome]} | {label} | exit status={status} bytes={saved.stat().st_size} | {saved.relative_to(HERE)}", flush=True)
            worst = max(worst, 2 if outcome == "denied" else 0)
        elif saved.is_file():
            equal = comparable(text) == comparable(saved.read_text(encoding="utf-8"))
            print(f"{'SAME' if equal else 'DIFFERENT'} | {label} | exit status={status} | printed text compared with the saved output, the lines of the opening log left out", flush=True)
            worst = max(worst, 0 if equal else 1)
        else:
            print(f"no saved output to compare with | {label} | exit status={status} | 'final-test --write' saves one", flush=True)
        worst = max(worst, status)
    return worst


def final_test(a) -> int:
    emit(ds.lock_lines(SPLITS))
    return test_side(a.write, True)


def everything(a) -> int:
    state = {"status": status(a)}
    if a.sandbox:
        state["pipeline-tests"] = pipeline_tests(a)
    else:
        print("pipeline-tests | not run | no --sandbox was given")
    state["idempotence"] = idempotence(a)
    print("all | exit status " + " ".join(f"{name}={s}" for name, s in state.items()))
    return combined(state.values())


def clone_test(a) -> int:
    """A repeat of the work in a fresh clone of the repository, in a sandbox outside the project. The tool "Central script/test_repeat_from_clone.py" does it and deletes the sandbox.

    The paths given with --add and --then are made absolute here, from the folder in which the request was typed, because the tool is started in its own folder.
    """
    if not a.sandbox:
        print("decision | not run | the test of a repeat from a clone needs --sandbox <a new folder outside the project>; it clones the repository there and copies original data there")
        return 2
    sandbox = a.sandbox.resolve()
    if sandbox.exists() or not outside_project(sandbox):
        print(f"decision | stop | the sandbox must not exist yet and must lie outside the project | {sandbox}")
        return 2
    options = ((["--uncommitted"] if a.uncommitted else []) + (["--training-side-only"] if a.training_side_only else [])
               + [text for path in a.add for text in ("--add", str(path.resolve()))] + [text for path in a.then for text in ("--then", str(path.resolve()))])
    return run(["test_repeat_from_clone.py", "--sandbox", str(sandbox), *options], HELPERS)


# segment name: (function, one line of help). The request of the user is mapped to a function here and nowhere else.
SEGMENTS = {
    "status": (status, "what is on disk; runs nothing"),
    "verify": (verify, "data integrity checks of the split pipeline"),
    "extract": (extract, "training and test copies from the downloads; never rewrites existing copies"),
    "pipeline-tests": (pipeline_tests, "tests of the pipeline code, in a sandbox; they need every dataset of the pipeline's table and are not started where one is absent"),
    "analysis": (analysis, "run analysis scripts and compare with the saved outputs; where a run gives an earlier table other content, a confirmation is asked for"),
    "idempotence": (idempotence, "verify, a second build of the datasets in use, the scripts several times, and the test side once it is opened and saved; no result may differ and no file may change"),
    "fingerprint": (fingerprint, "write or compare the record of data file characteristics"),
    "hashes": (hashes, "compare the files of code and of results with the list of hashes in force, or write that list anew (--write; it asks before it replaces a list with other content); a difference is reported with a warning and stops nothing"),
    "all": (everything, "status, pipeline-tests (with --sandbox), idempotence (which holds verify, a second build and the analysis)"),
    "open-test-set": (open_test_set, "the student's opening of a locked test set"),
    "final-test": (final_test, "the accepted test rule, the checks of the test side and the group summaries behind each difference, on the test copies; stops while a test set is locked; --write saves what they print, otherwise it is compared with the saved outputs"),
    "clone-test": (clone_test, "a repeat in a fresh clone of the repository, in a sandbox that is deleted at the end: build, verify, analysis, the test side with an opening in the clone's own log, and all; needs git; not a part of all"),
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
    ap.add_argument("--sandbox", type=Path, help="pipeline-tests, clone-test: a new folder outside the project")
    ap.add_argument("--uncommitted", action="store_true", help="clone-test: copy the working folder's changes of tracked files over the clone")
    ap.add_argument("--add", type=Path, action="append", default=[], help="clone-test: a file that git does not track yet and that the next commit is to hold; may be given several times")
    ap.add_argument("--then", type=Path, action="append", default=[], help="clone-test: a script that is started in the clone after the steps, in its own folder; may be given several times")
    ap.add_argument("--training-side-only", action="store_true", help="clone-test: log no opening in the clone and read no test copy there")
    ap.add_argument("--write", action="store_true", help="fingerprint: write the record; hashes: write the list of hashes in force; final-test: save what the test-side programs print as their saved outputs. "
                    "Where the file exists with other content, a question is put first and it is replaced only after the typed answer yes")
    ap.add_argument("--dataset", help="open-test-set: name of the dataset")
    ap.add_argument("--reason", help="open-test-set: the reason, in words")
    ap.add_argument("--student-decision", action="store_true", help="open-test-set: typed by the student; without it nothing is opened")
    a = ap.parse_args(argv)
    try:
        if a.segment in WARNED:
            warn_of_hash_mismatches()  # a warning for every monitored file with another SHA-256 than listed; it stops nothing, also where the comparison itself cannot be made
        return SEGMENTS[a.segment][0](a)
    except ValueError as error:
        print(f"decision | stop | {error}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
