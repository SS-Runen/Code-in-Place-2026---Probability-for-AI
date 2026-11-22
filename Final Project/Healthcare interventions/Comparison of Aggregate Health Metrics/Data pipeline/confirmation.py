"""Confirmation: a question that a program of this project prints, and that the person answers by typing (2026-11-22).

The student's order (decision record, entry 176): "Keep confirmation. Also, request confirmation in case of actions that
would overwrite previous output. Confirmation means the user must enter input to approve or deny an action."

What this file holds, for the programs that need a confirmation (the build of the copies, the central script, and the
runner and the list of hashes of the side calculations):
    reading(typed)                       how one typed line is read: "approve", "deny", "unclear" or "no input". Pure.
    ask(what, yes, no)                   prints the question, reads the answer from the standard input, and returns True only for yes
    write_text(path, text, what)         writes a file; where the file exists with other content it asks first
    summary(path), summary_of_content(data, name), first_different_line(a, b)
                                         what describes a file to the person who is asked: bytes, lines, columns, date of last
                                         change and SHA-256, and the number of the first line in which two contents differ
    guarded(folder, scratch, label, action)
                                         for a runner: keeps a copy of a folder's files, does the action (a run of a script that
                                         writes into the folder), and where the run has replaced earlier content with other content
                                         it asks; on no, the earlier content is put back

The rules of a question:
    - "yes" or "y" approves; "no" or "n" denies. Capital letters and spaces around the word do not matter.
    - Any other line is not an answer. The question is put again, at most ATTEMPTS times in all; after that the answer counts as no.
    - A line of MAX_ANSWER characters or more is not an answer either, whatever it begins with: the answer counts as no at once. The rest
      of that line is read and thrown away, so that what stands in it cannot answer a later question (added 2026-11-22, after a second
      reader of the code found that the rest of such a line stayed in the input, and that such a line counted as yes if it began with
      the word and spaces).
    - Where no input can be read (the input has ended, or the run has none: a run without a terminal), the answer counts as no.
      The program does not wait then, and the action is not done. Nothing else is stopped by that (decision record, entry 174).
    - No option of a command line answers a question ahead. An answer that reaches the standard input through a pipe is read
      like a typed one; the tests of the project use that, inside sandboxes and on made-up files.
    - With every question the files it is about are described (the student's order of entry 177 of the decision record: "Make
      sure that the checks include the aforementioned summaries of the files, like file hashes, column counts, or the information
      the code uses to check for sameness."). Lines that begin with "confirmation context" come before the question. They give,
      for the file as it was and for the content that would replace it or has replaced it: bytes, number of lines, number of
      columns (for a file whose name ends in .csv: the fields of its first line), date of last change, SHA-256, and the number
      of the first line in which the two differ. At most MAX_NAMED files are described in one question; the rest are counted.
    - The lines of a question are printed like every other line of the program. Where the answer is typed at a terminal while
      the program's printed text goes elsewhere (to a file, or to another program), the lines are also written to the terminal
      itself, so that the person sees what is asked; where the system has no such terminal device, to the error output.

What counts as overwriting: a file of earlier output gets other content, or is gone. Writing the same content again is not
counted: write_text writes nothing then, and guarded() asks nothing.

guarded() asks AFTER the script has written, because the scripts write their tables themselves: the copy that is kept before
the run is what makes the denial possible. If the question is interrupted (Ctrl-C), or the action itself is, or an error
comes up while the folder is compared after the run, every earlier file is put back as after a no. If putting back fails,
the kept copy is moved to a folder that is not removed, and a line names that folder. If the process is killed while the
question waits, the new content stays.

This file imports nothing of the project and reads no data file: it copies and hashes the files of a folder of code, tables
and saved outputs. Memory: an answer is read up to MAX_ANSWER characters; a folder with more than MAX_COPY_FILES files or
MAX_COPY_BYTES bytes is refused before anything is copied; files are copied, compared and hashed in blocks of BLOCK bytes.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import shutil
import sys
import tempfile
from pathlib import Path

YES, NO = ("yes", "y"), ("no", "n")
ATTEMPTS = 3                     # how often a question is put when the lines read are not answers
MAX_ANSWER = 200                 # characters of one line that are read as an answer
MAX_COPY_FILES = 2_000           # files of a folder of which a copy is kept
MAX_COPY_BYTES = 500_000_000     # bytes of such a folder
MAX_NAMED = 20                   # files named and described in one question
MAX_LINE = 1_000_000             # bytes of one line that are read when the columns of a first line are counted or two contents are compared line by line
BLOCK = 1 << 20


def reading(typed: str | None) -> str:
    """How one typed line is read: "approve", "deny" or "unclear"; None (no line could be read) is "no input". Pure."""
    if typed is None:
        return "no input"
    word = typed.strip().lower()
    return "approve" if word in YES else "deny" if word in NO else "unclear"


def read_line(stream) -> str | None:
    """One line of a text stream, at most MAX_ANSWER characters of it. None at the end of the input and where the stream cannot be read.

    Where the line is longer than what was read, the rest of it is read and thrown away, MAX_ANSWER characters at a time, up to the end of the line
    or of the input: what stands after the first MAX_ANSWER characters of a line must not be read as the answer to a later question.
    """
    if stream is None:
        return None
    try:
        line = stream.readline(MAX_ANSWER)
        rest = line
        while len(rest) >= MAX_ANSWER and not rest.endswith("\n"):     # the line goes on: read on to its end, and keep nothing of it
            rest = stream.readline(MAX_ANSWER)
    except (OSError, ValueError):
        return None
    return line or None


def say(line: str) -> None:
    print(line, flush=True)


def is_terminal(stream) -> bool:
    """True if a stream is a terminal (a keyboard and screen); False for a file, a pipe, a closed stream and for no stream."""
    try:
        return bool(stream is not None and stream.isatty())
    except (AttributeError, ValueError, OSError):
        return False


def shown_on_the_terminal_too(answer_from_terminal: bool, output_to_terminal: bool) -> bool:
    """True if a question has to be written to the terminal itself as well: the answer is typed at a terminal, and what the program prints does not go to one, so the person would not see the question. Pure."""
    return answer_from_terminal and not output_to_terminal


def to_terminal(line: str) -> str:
    """Write one line to the person's terminal: the terminal device of this process where the system has one (/dev/tty), otherwise the error output. Returns where the line went."""
    try:
        with open("/dev/tty", "w", encoding="utf-8") as terminal:
            terminal.write(line + "\n")
        return "terminal"
    except OSError:
        print(line, file=sys.stderr, flush=True)
        return "error output"


def teller(out=say, stream=None):
    """The function with which the lines of a question are printed: out, and where the answer is typed at a terminal while the program's printed text does not go to one, the terminal itself as well.

    stream: where the answer is read from; None means the standard input as it is now.
    """
    stream = sys.stdin if stream is None else stream
    if not shown_on_the_terminal_too(is_terminal(stream), is_terminal(sys.stdout)):
        return out

    def both(line: str) -> None:
        out(line)
        to_terminal(line)
    return both


def ask(what: str, yes: str, no: str, stream=None, out=say) -> bool:
    """Put one question to the person and return True only if the answer is yes.

    what: what would happen, in words. yes, no: what each answer leads to. stream: where the answer is read from; None means the
    standard input as it is when the question is put. out: the function that prints a line.
    Every line that is printed begins with "confirmation", so that a log shows that a question was put and how it ended.
    Where the answer is typed at a terminal and the program's printed text does not go to a terminal, each line is also
    written to the terminal itself (to_terminal).
    """
    stream = sys.stdin if stream is None else stream
    out = teller(out, stream)
    out(f"confirmation needed | {what} | yes = {yes} | no = {no}")
    for attempt in range(1, ATTEMPTS + 1):
        out("confirmation | type yes or no, then the Enter key | y and n count as well, in small or capital letters; after any other line the question is put again, three times at most")
        line = read_line(stream)
        kind = reading(line)
        if kind == "no input":
            out("confirmation | no input could be read (the input has ended, or this run has no terminal) | counted as no | denied")
            return False
        if len(line) >= MAX_ANSWER and not line.endswith("\n"):     # a line that goes on beyond what is read is not an answer, whatever it begins with
            out(f"confirmation | the line has {MAX_ANSWER} characters or more and is not an answer | counted as no | denied")
            return False
        if kind == "approve":
            out("confirmation | answer read=yes | approved")
            return True
        if kind == "deny":
            out("confirmation | answer read=no | denied")
            return False
        out(f"confirmation | not an answer (yes or no is needed) | attempt {attempt} of {ATTEMPTS}")
    out(f"confirmation | no answer in {ATTEMPTS} attempts | counted as no | denied")
    return False


def sha256_file(path: Path) -> str:
    """SHA-256 of a file, read in blocks."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            h.update(block)
    return h.hexdigest()


def changed_at(path: Path) -> str:
    """Date and time of the last change of a file, to the minute, local time."""
    return dt.datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")


def shape(stream, name: str) -> tuple[int, int, str, str]:
    """(bytes, lines, columns, SHA-256) of a content, read from a binary stream in blocks.

    lines: the line ends, and one more for a last line without a line end. columns: for a name that ends in .csv, the number of
    fields of the first line (of which at most MAX_LINE bytes are read); for any other name "-"; "?" where the first line cannot be read as text.
    A line end inside a quoted field of the first line is not followed: the count is then that of the first line as it stands in the file.
    """
    first = stream.readline(MAX_LINE)
    h, size, lines, last = hashlib.sha256(first), len(first), first.count(b"\n"), first[-1:]
    for block in iter(lambda: stream.read(BLOCK), b""):
        h.update(block)
        size += len(block)
        lines += block.count(b"\n")
        last = block[-1:]
    lines += 0 if last in (b"", b"\n") else 1
    columns = "-"
    if name.lower().endswith(".csv"):
        try:
            columns = str(len(next(csv.reader([first.decode("utf-8").rstrip("\r\n")]), [])))
        except (UnicodeDecodeError, csv.Error):
            columns = "?"
    return size, lines, columns, h.hexdigest()


def summary(path: Path, changed: str | None = None) -> str:
    """A file described by what the code compares: bytes, lines, columns, date of last change, SHA-256; "absent" where there is no such file.

    changed: the date to print in the place of the file's own (for a kept copy of a file, whose own date is that of the copying).
    """
    if not path.is_file():
        return "absent"
    with open(path, "rb") as fh:
        size, lines, columns, digest = shape(fh, path.name)
    return f"bytes={size} lines={lines} columns={columns} changed={changed or changed_at(path)} sha256={digest}"


def summary_of_content(data: bytes, name: str) -> str:
    """A content that is not on disk yet, described like a file: bytes, lines, columns, SHA-256. name: the name of the file it is meant for."""
    size, lines, columns, digest = shape(io.BytesIO(data), name)
    return f"bytes={size} lines={lines} columns={columns} sha256={digest}"


def first_different_line(a, b) -> int:
    """The number (from 1) of the first line in which two binary streams differ; 0 if they are equal. Lines are read up to MAX_LINE bytes at a time."""
    number = 0
    while True:
        number += 1
        line_a, line_b = a.readline(MAX_LINE), b.readline(MAX_LINE)
        if line_a != line_b:
            return number
        if not line_a:
            return 0


def same_content(path: Path, data: bytes) -> bool:
    """True if the file exists and holds exactly these bytes. The file is read in blocks."""
    if not path.is_file() or path.stat().st_size != len(data):
        return False
    with open(path, "rb") as fh:
        position = 0
        while position < len(data):
            block = fh.read(BLOCK)
            if not block or block != data[position:position + len(block)]:
                return False
            position += len(block)
        return fh.read(1) == b""


def write_decision(exists: bool, same: bool) -> str:
    """What a guarded write does before any question: "create" (no such file), "unchanged" (the file holds this content already) or "ask" (it holds other content). Pure."""
    return "create" if not exists else "unchanged" if same else "ask"


def write_text(path: Path, text: str, what: str, question=None, out=say) -> str:
    """Write a text file (UTF-8, line ends as given). Where the file exists with other content, the person is asked first.

    what: the file in words, for the question. question: the function that asks (what, yes, no) -> bool; None means ask().
    out: the function that prints a line. Before the question, three lines describe the file as it is, the content that would be
    written, and the first line in which they differ.
    Returns "created", "unchanged" (the file held this content already; nothing was written), "replaced" (the person said yes)
    or "denied" (the person said no, or no answer could be read; the file is as it was).
    """
    data = text.encode("utf-8")
    decision = write_decision(path.exists(), same_content(path, data))
    if decision == "unchanged":
        return "unchanged"
    if decision == "create":
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "xb") as fh:
            fh.write(data)
        return "created"
    tell = teller(out)
    tell(f"confirmation context | {what} | the file as it is | {path.name} | {summary(path)}")
    tell(f"confirmation context | {what} | the content that would be written | {path.name} | {summary_of_content(data, path.name)}")
    with open(path, "rb") as fh:
        tell(f"confirmation context | {what} | first line in which the two differ={first_different_line(fh, io.BytesIO(data))}")
    approved = (question or ask)(f"{what} exists with other content and would be overwritten | file={path.name} bytes now={path.stat().st_size} bytes to be written={len(data)}",
                                 "the file is replaced", "the file stays as it is")
    if not approved:
        return "denied"
    path.write_bytes(data)
    return "replaced"


def state_of(folder: Path, left_out: tuple[str, ...] = ()) -> dict[str, str]:
    """{path from the folder, with forward slashes: SHA-256} of every file under a folder, cache folders left out, and the files named in left_out (paths from the folder) left out."""
    out = {}
    for p in folder.rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts and p.relative_to(folder).as_posix() not in left_out:
            if len(out) >= MAX_COPY_FILES:
                raise SystemExit(f"STOP: more than {MAX_COPY_FILES} files in {folder.name}; no copy of its earlier files can be kept, so nothing is run there")
            out[p.relative_to(folder).as_posix()] = sha256_file(p)
    return out


def replaced(before: dict, after: dict) -> list:
    """The files of before that have other content in after, or are not in after: earlier content that is gone. Sorted. Files that are only in after are new and are not named. Pure."""
    return sorted(name for name in before if after.get(name) != before[name])


def keep_copy(folder: Path, target: Path) -> int:
    """Copy every file under a folder (cache folders left out) into target, which must not exist yet. Returns the number of files.

    The sizes are added up first: above MAX_COPY_FILES files or MAX_COPY_BYTES bytes nothing is copied and the program stops.
    """
    files, size = [], 0
    for p in folder.rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts:
            files.append(p)
            size += p.stat().st_size
            if len(files) > MAX_COPY_FILES or size > MAX_COPY_BYTES:
                raise SystemExit(f"STOP: {folder.name} holds more than {MAX_COPY_FILES} files or {MAX_COPY_BYTES} bytes; no copy of its earlier files can be kept, so nothing is run there")
    target.mkdir(parents=True)
    for p in files:
        place = target / p.relative_to(folder)
        place.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, place)
    return len(files)


def put_back(copy: Path, folder: Path, names) -> int:
    """Copy the named files from a kept copy back into the folder, over what is there. Returns the number of files."""
    count = 0
    for name in names:
        place = folder / name
        place.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(copy / name, place)
        count += 1
    return count


def guarded(folder: Path, scratch: Path, label: str, action, question=None, out=say, left_out: tuple[str, ...] = ()):
    """Do an action that may write into a folder, and let the person decide whether earlier content of the folder may be lost.

    folder: the folder of a script. scratch: a folder that does not exist yet, outside the project; the copy of the earlier files
    is kept there and removed at the end. label: the script in words, for the question. action: a function without arguments
    (the run). question: the function that asks; None means ask(). out: the function that prints a line.
    Returns (what action returned, outcome, names). outcome: "nothing replaced" (every earlier file has its earlier content; no
    question was put), "approved" (the person said yes; the new content stays) or "denied" (the earlier content was put back).
    names: the earlier files that the action had given other content or removed.
    Before the question, each of those files (at most MAX_NAMED) is described in one line: its content before the run and its
    content now, each by bytes, lines, columns, date and SHA-256, and the first line in which they differ.
    left_out: files of the folder (paths from it) that are not hashed, not compared, not asked about and not put back: the documents that
    no program writes (the student's order of 2026-11-23, decision record, entry 186: "The hash checks should always skip them.").
    """
    state_of_checked = lambda: state_of(folder, left_out)
    before = state_of_checked()
    dates = {name: changed_at(folder / name) for name in before}     # the dates of the earlier files; the kept copies get the date of the copying
    keep_copy(folder, scratch)

    def describe(names) -> None:
        """One line per file (at most MAX_NAMED): the earlier content, from the kept copy, and what is in the folder now, by what the code compares."""
        tell = teller(out)
        for name in names[:MAX_NAMED]:
            now = folder / name
            differs = ""
            if now.is_file():
                with open(scratch / name, "rb") as earlier, open(now, "rb") as later:
                    differs = f" | first line in which the two differ={first_different_line(earlier, later)}"
            tell(f"confirmation context | {label} | {name} | before the run: {summary(scratch / name, dates[name])} | now: {summary(now)}{differs}")
        if len(names) > MAX_NAMED:
            tell(f"confirmation context | {label} | {len(names) - MAX_NAMED} more files were given other content or removed and are not described here")

    def back(names) -> None:
        """Put the named earlier files back and say so. Where that fails, the kept copy is moved to a folder that is not removed, a line names it, and the error goes on."""
        try:
            put_back(scratch, folder, names)
            now = state_of_checked()
        except BaseException:
            kept = Path(tempfile.mkdtemp(prefix="earlier output kept ")) / "copy"
            shutil.copytree(scratch, kept)
            out(f"earlier output could NOT be put back | {label} | files={len(names)} | a copy of the earlier files of the folder is kept and is not removed | {kept}")
            raise
        out(f"earlier output put back | {label} | files={len(names)} | each with its content of before the run={'yes' if all(now.get(n) == before[n] for n in names) else 'NO'}")

    try:
        try:
            result = action()
            names = replaced(before, state_of_checked())
        except BaseException:
            back(sorted(before))             # the run or the comparison after it did not end: every earlier file is put back, whether or not it was given other content
            raise
        if not names:
            return result, "nothing replaced", names
        shown = "; ".join(names[:MAX_NAMED]) + (f"; and {len(names) - MAX_NAMED} more" if len(names) > MAX_NAMED else "")
        try:
            describe(names)
            approved = (question or ask)(f"{label} has given earlier output other content, or removed it | files={len(names)}: {shown}",
                                         "the new content stays", "the earlier content is put back")
        except BaseException:
            back(names)
            raise
        if approved:
            return result, "approved", names
        back(names)
        return result, "denied", names
    finally:
        shutil.rmtree(scratch, ignore_errors=True)   # the copy that this call made, in a folder that did not exist before it
