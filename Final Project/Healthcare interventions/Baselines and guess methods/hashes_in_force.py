"""The list of hashes in force of this folder: compare its files with the list, or write the list anew (2026-11-22; decision record, entries 173 to 175).

    python -I -B hashes_in_force.py            compares the files of this folder that the list holds with the SHA-256 that "Hashes in force.sha256" names
    python -I -B hashes_in_force.py --write    writes that list anew from the files as they are now; where the list exists with other content it asks first,
                                               and replaces it only after the typed answer yes (decision record, entry 176). Before the question it names
                                               the files that differ from the list, each with its listed SHA-256 and its SHA-256 now (entry 177)

Two lists lie in this folder, and they say different things. "Recorded before the test.sha256" says what 51 files,
of this folder and of the analysis pipeline, were on 2026-11-22 at 10:48, before a test set was opened. It is a record
of that moment, and this script never writes it. "Hashes in force.sha256" says what the files of this folder are now.

The student's orders of 2026-11-22. Entry 173: "Once the pipeline has no detectable errors, you may treat the hashes of
the tracked files you monitor using hashes as the authoritative or preferred hashes." So the list in force is written
anew after a change, once every check of the pipeline and of this folder has passed; README.md of this folder names
those checks. This script cannot know whether they passed, and does not look. The list is written last (entry 183:
"Make sure to finalize file edits or states and finish the "final state", including checks and bug fixes, of all function
throughout the whole research and analysis steps (baselines, main research question answers, ad hoc calculations, etc.) before locking in any hases."):
first every edit of a listed file is finished, then every check of every part passes on those final files, then --write. Entry 174: "Treat hash mismatches as
incidents that should trigger a warning. You may require user input to confirm whether the pipeline should continue or
not, but do not treat hash mismatches as unconditional blockers against running any function of the research pipeline
or the whole pipeline." So a file with another SHA-256 than listed is reported in a line that begins with
"warning | hash mismatch", and nothing is stopped by it: run_all.py prints the same warnings before its runs and then
runs everything as it would have (it calls warning_lines() below).

The files of the list in force: every file of this folder, except README.md, the two lists, and the document that no
program writes, which the table COMMENTARY names (added 2026-11-22 at the student's order of entry 181 of the decision
record: "The file checks should only apply to analysis steps, not to metadata or commentary." The student chose in
entry 182 that the documents which a script writes stay listed, as results). README.md and that document are edited
directly, by the student or by the AI; a change of one of them gives no warning. After it has written or compared, this script
names in one line the files that the list does not hold. The files of the
analysis pipeline have a list of their own in the method folder, kept by the central script (segment "hashes").
Without an option this script also says, for the 51 files of the list of what stood before the test, how many have
the SHA-256 of that list now. That is a statement about the past, not a check, and it changes no exit status.

This script reads files only to hash them, in blocks, and prints no value of a file. The list holds no date, so
writing it twice from unchanged files gives the same bytes.
Exit status: 0 no file differs from the list in force, or the list was written or holds this content already; 1 a file has other content, is absent, or is named by the list and no longer among the files it holds (the list is then out of date, and --write brings it up to date); 2 a list is absent, or the list was not replaced because the person said no.
Memory: a list is read whole and refused above MAX_LIST_BYTES; at most MAX_FILES files are listed; files are hashed in blocks of BLOCK bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pipeline_access   # puts the folders of the pipeline on the import path; it reads no data
import confirmation      # of the pipeline: the question that the person answers by typing, before a list with other content is replaced
sys.path.insert(0, str(pipeline_access.METHOD / "Central script"))
import disk_state as ds  # of the central script: the lines that name the files which differ from a list of hashes, shown before the question (imported, not changed)

BEFORE = HERE / "Recorded before the test.sha256"
IN_FORCE = HERE / "Hashes in force.sha256"
# Commentary: the document of this folder, besides README.md, that no program writes; it is edited directly, by the student or by the AI. The student's order of 2026-11-22 (decision record, entries 181 and 182):
# "The file checks should only apply to analysis steps, not to metadata or commentary." A document that a script writes is a result and stays listed.
COMMENTARY = ("3 Earlier trials/Earlier trials.md",)
NOT_LISTED = ("README.md", BEFORE.name, IN_FORCE.name) + COMMENTARY   # files of this folder that the list in force does not hold
BLOCK = 1 << 20
MAX_LIST_BYTES = 4_000_000
MAX_FILES = 10_000
HEADING = (
    'Hashes in force of the folder "Baselines and guess methods": SHA-256 of its files, as they were when this list was last written.',
    "Written by:  python -I -B hashes_in_force.py --write   (decision record, entries 173 to 177). Where this list exists with other content, that command asks before it replaces it.",
    'The student\'s orders of 2026-11-22: "Once the pipeline has no detectable errors, you may treat the hashes of the tracked files you monitor using hashes as the authoritative or preferred hashes."',
    'And: "Treat hash mismatches as incidents that should trigger a warning. You may require user input to confirm whether the pipeline should continue or not, but do not treat hash mismatches as unconditional blockers against running any function of the research pipeline or the whole pipeline."',
    "So this list stops nothing. run_all.py warns of a file below that has another SHA-256, and then runs everything as it would have.",
    'Another list lies beside this one and says another thing: "Recorded before the test.sha256" says what the files were on 2026-11-22 at 10:48, before a test set was opened. It is not changed.',
    "Where a file below has another SHA-256 than in that earlier list, a comment line above it says so, and README.md of this folder gives the reason.",
    "The list is written anew after a change, as the last step: first every edit of a listed file is finished, then every check of every part passes on those final files (the student's order of 2026-11-22, decision record, entry 183).",
    "README.md names the checks, and says when the list was last written. The list holds no date.",
    'Not listed, by the student\'s order of 2026-11-22 ("The file checks should only apply to analysis steps, not to metadata or commentary."; decision record, entries 181 and 182): the document that no program writes, which is edited directly: ' + "; ".join(COMMENTARY) + ".",
    "A change of that document, or of README.md, gives no warning. A document that a script writes is a result and is listed.",
    "Listed: every file of this folder except README.md, the two lists and the document named above. Paths are written from this folder. To compare without this script, from this folder:",
    '    sha256sum -c "Hashes in force.sha256"',
)
DIFFERS = "# the next file has another SHA-256 than before the test, which was "
WRITTEN = {"created": "written", "unchanged": "unchanged, nothing written (it holds this content already)", "replaced": "written anew after the person's yes", "denied": "NOT written (the person said no, or no answer could be read); it is as it was"}


def sha256_file(path: Path) -> str:
    """SHA-256 of a file, read in blocks."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            h.update(block)
    return h.hexdigest()


def read_list(text: str) -> dict[str, str]:
    """{path: SHA-256} of a list in the form of sha256sum; comment lines and empty lines are left out. Pure."""
    return {line[66:]: line[:64] for line in text.splitlines() if line and not line.startswith("#")}


def incidents(listed: dict[str, str], now: dict[str, str]) -> tuple[list[str], list[str], list[str]]:
    """(paths whose SHA-256 now is not the listed one, listed paths that are not among now, paths that are not listed), each sorted. Pure.

    A listed path that is not among now is a file that is gone, or a file that is no longer among the files the list holds; still_there tells the two apart.
    """
    return (sorted(p for p in listed if p in now and now[p] != listed[p]), sorted(p for p in listed if p not in now), sorted(p for p in now if p not in listed))


def list_text(now: dict[str, str], before: dict[str, str]) -> str:
    """The text of the list in force. Pure.

    now: {path: SHA-256 now}. before: {path: SHA-256 before the test}; a file of now that has another SHA-256 there gets a comment line above it.
    """
    lines = [f"# {line}" for line in HEADING]
    for path in sorted(now):
        if path in before and before[path] != now[path]:
            lines.append(DIFFERS + before[path])
        lines.append(f"{now[path]}  {path}")
    return "\n".join(lines) + "\n"


def still_there(absent: list[str]) -> list[str]:
    """Those of the listed paths which are not among the files the list holds now and which exist as files in this folder: the list names them, and what is listed was changed after the list was written. They are not gone, so they are not called absent."""
    return [path for path in absent if (HERE / path).is_file()]


def warning_text(other: list[str], absent: list[str], listed: dict[str, str], now: dict[str, str], kept: tuple[str, ...] | list[str] = ()) -> list[str]:
    """The warning lines for files that differ from the list in force; no line if none differs. kept: those of absent that exist as files all the same (still_there). Pure."""
    lines = [f"warning | hash mismatch | {path} | SHA-256 in the list of hashes in force begins {listed[path][:16]} | SHA-256 now begins {now[path][:16]}" for path in other]
    lines += [f"warning | hash mismatch | {path} | named in the list of hashes in force, and {'no longer among the checked files (the file exists)' if path in kept else 'absent now'}" for path in absent]
    if lines:
        lines.append(f"warning | hash mismatch | files with another SHA-256 than listed={len(other)} listed and absent={len(absent) - len(kept)}" + (f" listed and no longer checked={len(kept)}" if kept else "") + " | the run goes on: a hash mismatch stops nothing | "
                     "'hashes_in_force.py' lists every difference; 'hashes_in_force.py --write' records the files as they are, once the checks have passed")
    return lines


def read_whole(path: Path) -> str:
    if path.stat().st_size > MAX_LIST_BYTES:
        raise SystemExit(f"STOP: {path.name} is above {MAX_LIST_BYTES} bytes")
    return path.read_text(encoding="utf-8")


def files_now() -> dict[str, str]:
    """{path from this folder: SHA-256} of every file of this folder that the list in force holds: all but NOT_LISTED and cache folders."""
    out = {}
    for p in HERE.rglob("*"):
        rel = p.relative_to(HERE).as_posix()
        if p.is_file() and "__pycache__" not in p.parts and rel not in NOT_LISTED:
            if len(out) >= MAX_FILES:
                raise SystemExit(f"STOP: more than {MAX_FILES} files in {HERE.name}")
            out[rel] = sha256_file(p)
    return out


def left_out_line() -> str:
    """One line that names the files of NOT_LISTED which exist in this folder: what a comparison with the list in force does not cover."""
    names = [name for name in NOT_LISTED if (HERE / name).is_file()]
    return f"not in the file checks | README.md, the two lists, and the document that no program writes: the file checks apply to analysis steps, not to commentary | files={len(names)} | {'; '.join(names)}"


def warning_lines() -> list[str]:
    """The warning lines for this folder's files, for a runner to print before it starts. With no list in force, or no difference, an empty list. It stops nothing."""
    if not IN_FORCE.is_file():
        return []
    listed, now = read_list(read_whole(IN_FORCE)), files_now()
    other, absent, _ = incidents(listed, now)
    return warning_text(other, absent, listed, now, still_there(absent))


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compare the files of this folder with the list of hashes in force, or write that list anew.")
    ap.add_argument("--write", action="store_true", help="write the list anew from the files as they are now; do this after a change, once every check has passed")
    a = ap.parse_args(argv)
    before = read_list(read_whole(BEFORE)) if BEFORE.is_file() else {}
    now = files_now()
    if a.write:
        text = list_text(now, before)
        if IN_FORCE.is_file():
            listed = read_list(read_whole(IN_FORCE))
            print(f"the list as it is | {IN_FORCE.name} | files listed={len(listed)} | sha256 of the list {sha256_file(IN_FORCE)}")
            if not confirmation.same_content(IN_FORCE, text.encode("utf-8")):     # a question follows: first, which files differ from the list, by what is compared (as the central script does for its list; added 2026-11-22)
                tell = confirmation.teller()
                for line in ds.hash_incident_lines(listed, now, kept=still_there(incidents(listed, now)[1])):
                    tell("confirmation context | the list of hashes in force of the side calculations | " + line)
        outcome = confirmation.write_text(IN_FORCE, text, "the list of hashes in force of the side calculations")
        since = [path for path in sorted(now) if path in before and before[path] != now[path]]
        print(f"list {WRITTEN[outcome]} | {IN_FORCE.name} | files={len(now)} | of them in the list of what stood before the test={sum(1 for p in now if p in before)}, with another SHA-256 than there={len(since)} | sha256 of the list {sha256_file(IN_FORCE)}")
        for path in since:
            print(f"    other than before the test | {path}")
        print(left_out_line())
        return 2 if outcome == "denied" else 0
    if not IN_FORCE.is_file():
        print(f"decision | stop | the list of hashes in force is absent; --write makes it | {IN_FORCE.name}")
        return 2
    listed = read_list(read_whole(IN_FORCE))
    other, absent, unlisted = incidents(listed, now)
    kept = still_there(absent)
    print(f"hashes in force | files listed={len(listed)} with the listed SHA-256={len(listed) - len(other) - len(absent)} other content={len(other)} absent={len(absent) - len(kept)}" + (f" listed and no longer checked={len(kept)}" if kept else "") + f" | files not in the list={len(unlisted)} | sha256 of the list {sha256_file(IN_FORCE)}")
    for line in warning_text(other, absent, listed, now, kept):
        print(line)
    for path in unlisted:
        print(f"    not in the list | {path}")
    print(left_out_line())
    if before:   # a statement about the past: how many of the files recorded before the test are as they were then; the paths that begin with ../ are files of the analysis pipeline
        state = {path: (sha256_file(HERE / path) if (HERE / path).is_file() else "") for path in before}
        since = [path for path in before if state[path] and state[path] != before[path]]
        print(f"the list of what stood before the test | files={len(before)} with the SHA-256 of that list now={sum(1 for p in before if state[p] == before[p])} with another={len(since)} absent={sum(1 for p in before if not state[p])}")
        for path in since:
            print(f"    other than before the test | {path}")
    return 1 if other or absent else 0


if __name__ == "__main__":
    sys.exit(main())
