"""Runs the commands of a manifest, saves what each prints, and compares each standard output byte for byte with a reference file.

Written by a helper agent (`program-writer`, Claude Fable 5.2) on 2026-12-14 from brief 1 of the review folder this file stands in.

Use
  python -I -B replay_against_references.py --manifest M.tsv --output-dir DIR --results R.tsv [--define NAME=VALUE ...] [--base-dir DIR] [--only LABEL[,LABEL...]] [--jobs N] [--memory-limit-bytes N] [--working-dir DIR]

The manifest
  A tab-separated text with a header line and exactly the columns `label`, `argv_json`, `stdin_path`, `reference_path`, `timeout_seconds` (in any order). Cells are split at tabs only; there is no quoting, so a cell cannot hold a tab (inside `argv_json` a tab is written as the JSON escape \\t). Lines that are empty are skipped.
  - `label`: letters, digits, `_`, `-`, `.` only; no label twice.
  - `argv_json`: a JSON array of strings, the program and its arguments. The command is started without a shell.
  - `stdin_path`: a file that the command reads as standard input, or empty (the command then reads the null device).
  - `reference_path`: the file that the command's standard output is compared with. The file may be missing; that is a result (`reference_missing`), not an error.
  - `timeout_seconds`: a number above 0 and at most 86400.
  Placeholders: `{name}` (a name of letters, digits and `_` that does not begin with a digit) inside an item of `argv_json`, inside `stdin_path` and inside `reference_path` is replaced by the value given with `--define name=VALUE`. The replacement is done once and not again on the inserted value, so `--define x={x}` leaves the text `{x}` as it is. A placeholder that has no definition is a manifest error. Braces that do not have the form `{name}` are left alone. The whole manifest is checked, also the rows that `--only` leaves out.
  Relative `stdin_path` and `reference_path` are resolved against `--base-dir` (default: the current directory). Items of `argv_json` are never changed apart from placeholders; a relative path among them is seen by the command from `--working-dir`, the directory in which every command is started (default: `--base-dir`).

What a run does
  For each chosen row the command runs with standard output going to `<output-dir>/<label>.stdout.txt` and standard error to `<output-dir>/<label>.stderr.txt`; both are written by the command itself straight to disk. Each command is the leader of a new process group and gets the limit `--memory-limit-bytes` on its address space (`resource.setrlimit(RLIMIT_AS)`, set in the child before the command starts; when this runner's own hard limit is lower, the hard limit is used and one line on standard error says so). At the timeout the whole process group is killed. When a command has ended, what is left of its process group is killed too, so that the output file is final before it is compared. Up to `--jobs` commands run at the same time. When all commands have ended, each standard output is compared with its reference in chunks of 65536 bytes.

The results table (`--results`, tab-separated, rows in manifest order)
  `label`, `exit_code` (the command's exit code; a negative number -N means it was ended by signal N; `not_started` when the command could not be started, in which case the reason stands in the stderr file), `timed_out` (yes/no), `seconds` (from start to end as this runner saw it, one decimal), `stdout_bytes`, `stderr_bytes`, `stdout_sha256`, `reference_bytes`, `reference_sha256` (both empty when the reference is missing), `identical` (`yes`, `no`, `reference_missing`), `first_differing_line` (1-based number of the line that holds the first differing byte, where a line ends at a line feed; empty unless `identical` is `no`), `new_line_there`, `reference_line_there` (that line in the new output and in the reference, without its line feed, cut to its first 200 characters; then tabs are replaced by spaces and every other control character by `\\xNN`; empty when the file ends before that line). The two line cells can look alike although the files differ: when the difference lies beyond the 200th character of the line, when one file only lacks the final line feed, or when the differing bytes are not valid UTF-8 (shown as the replacement character).

Standard output of the runner
  One line per label (`label`, `identical`, `exit_code`, `seconds`), in manifest order, then the line `identical_counts yes <n> no <n> reference_missing <n>`, all tab-separated. Standard error holds one line when a command starts and one when it ends.

Exit code
  0 when the runner itself worked (a difference, a non-zero exit code of a command and a timeout are results). 2 for a manifest error: missing or unknown column, a row with the wrong number of cells, an empty, unsafe or duplicate label, bad JSON, an `argv_json` that is not a non-empty array of strings, an undefined placeholder, a bad `timeout_seconds`, a `stdin_path` of a chosen row that is not a file. 3 for a wrong argument (also a label of `--only` that the manifest does not hold) and for a refusal to overwrite: the runner never overwrites; when the results file or an output file of a chosen label exists, it stops before any command runs.

Bounds on memory: the manifest is at most 5,000,000 bytes and 10,000 rows; outputs are never held in memory (the commands write them to disk; hashing and comparing read 65536 bytes at a time; at most 808 bytes of a differing line are read).

The functions that compute are pure (they take values and return values). Reading and writing files, starting processes, the clock and printing happen in the functions under the heading "input and output" and in `main`.
"""

import argparse
import hashlib
import json
import os
import re
import resource
import signal
import subprocess
import sys
import time

MANIFEST_COLUMNS = ("label", "argv_json", "stdin_path", "reference_path", "timeout_seconds")
RESULT_COLUMNS = ("label", "exit_code", "timed_out", "seconds", "stdout_bytes", "stderr_bytes", "stdout_sha256", "reference_bytes", "reference_sha256", "identical", "first_differing_line", "new_line_there", "reference_line_there")
MAX_MANIFEST_BYTES = 5_000_000
MAX_MANIFEST_ROWS = 10_000
MAX_ARGV_ITEMS = 10_000
MAX_TIMEOUT_SECONDS = 86_400.0
MAX_JOBS = 8
CHUNK_BYTES = 65_536
LINE_CUT_CHARACTERS = 200
LINE_READ_BYTES = 4 * LINE_CUT_CHARACTERS + 8
POLL_SECONDS = 0.02
DEFAULT_MEMORY_LIMIT_BYTES = 4_000_000_000
EXIT_OK = 0
EXIT_MANIFEST_ERROR = 2
EXIT_ARGUMENT_OR_REFUSAL = 3

SAFE_LABEL = re.compile(r"[A-Za-z0-9_.\-]+")
DEFINITION_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


class ManifestError(ValueError):
    """The manifest cannot be used as it is written."""


class ArgumentError(ValueError):
    """An argument of the command line cannot be used."""


# ---------- pure functions ----------

def parse_definitions(define_items):
    """Turns the texts `NAME=VALUE` of `--define` into a dictionary. The value is everything after the first `=` and may be empty. Raises ArgumentError for a text without `=`, a name that is not letters, digits and `_`, or a name given twice."""
    definitions = {}
    for item in define_items:
        name, separator, value = item.partition("=")
        if not separator:
            raise ArgumentError("--define needs NAME=VALUE, got %r" % item)
        if not DEFINITION_NAME.fullmatch(name):
            raise ArgumentError("--define name %r is not made of letters, digits and _" % name)
        if name in definitions:
            raise ArgumentError("--define name %r is given twice" % name)
        definitions[name] = value
    return definitions


def substitute_placeholders(text, definitions, where):
    """Replaces every `{name}` in `text` by `definitions[name]`, once (an inserted value is not searched again). Raises ManifestError that names `where` when a name has no definition."""
    def replacement(match):
        name = match.group(1)
        if name not in definitions:
            raise ManifestError("%s: placeholder {%s} has no --define" % (where, name))
        return definitions[name]
    return PLACEHOLDER.sub(replacement, text)


def parse_manifest_text(text, definitions):
    """Checks the text of a manifest and returns its rows in order: a list of dictionaries with `label` (text), `argv` (list of texts, placeholders replaced), `stdin_path` and `reference_path` (texts, placeholders replaced, not yet resolved), `timeout_seconds` (float). Raises ManifestError for everything the module docstring lists as a manifest error except a missing stdin file (that needs the disk). At most MAX_MANIFEST_ROWS rows."""
    lines = [line.rstrip("\r") for line in text.split("\n")]
    numbered = [(number, line) for number, line in enumerate(lines, start=1) if line != ""]
    if not numbered:
        raise ManifestError("the manifest is empty")
    header = numbered[0][1].split("\t")
    unknown = [name for name in header if name not in MANIFEST_COLUMNS]
    if unknown:
        raise ManifestError("unknown column(s) in the header: %s" % ", ".join(repr(name) for name in unknown))
    missing = [name for name in MANIFEST_COLUMNS if name not in header]
    if missing:
        raise ManifestError("missing column(s) in the header: %s" % ", ".join(missing))
    if len(header) != len(set(header)):
        raise ManifestError("a column stands twice in the header")
    if len(numbered) - 1 > MAX_MANIFEST_ROWS:
        raise ManifestError("the manifest has more than %d rows" % MAX_MANIFEST_ROWS)
    rows = []
    seen_labels = set()
    for number, line in numbered[1:]:
        cells = line.split("\t")
        where = "line %d" % number
        if len(cells) != len(header):
            raise ManifestError("%s: %d cells, the header has %d" % (where, len(cells), len(header)))
        cell = dict(zip(header, cells))
        label = cell["label"]
        if not SAFE_LABEL.fullmatch(label):
            raise ManifestError("%s: label %r is empty or holds characters other than letters, digits, _, - and ." % (where, label))
        if label in seen_labels:
            raise ManifestError("%s: label %r stands twice" % (where, label))
        seen_labels.add(label)
        try:
            argv = json.loads(cell["argv_json"])
        except ValueError as error:
            raise ManifestError("%s (label %s): argv_json is not JSON: %s" % (where, label, error)) from None
        if not isinstance(argv, list) or not argv or len(argv) > MAX_ARGV_ITEMS or not all(isinstance(item, str) for item in argv):
            raise ManifestError("%s (label %s): argv_json must be a JSON array of 1 to %d strings" % (where, label, MAX_ARGV_ITEMS))
        argv = [substitute_placeholders(item, definitions, "%s (label %s), argv_json" % (where, label)) for item in argv]
        if any("\x00" in item for item in argv) or argv[0] == "":
            raise ManifestError("%s (label %s): argv_json holds a NUL character or an empty program name" % (where, label))
        try:
            timeout_seconds = float(cell["timeout_seconds"])
        except ValueError:
            raise ManifestError("%s (label %s): timeout_seconds %r is not a number" % (where, label, cell["timeout_seconds"])) from None
        if not (0.0 < timeout_seconds <= MAX_TIMEOUT_SECONDS):
            raise ManifestError("%s (label %s): timeout_seconds must be above 0 and at most %d" % (where, label, MAX_TIMEOUT_SECONDS))
        reference_path = substitute_placeholders(cell["reference_path"], definitions, "%s (label %s), reference_path" % (where, label))
        if reference_path == "":
            raise ManifestError("%s (label %s): reference_path is empty" % (where, label))
        rows.append({
            "label": label,
            "argv": argv,
            "stdin_path": substitute_placeholders(cell["stdin_path"], definitions, "%s (label %s), stdin_path" % (where, label)),
            "reference_path": reference_path,
            "timeout_seconds": timeout_seconds,
        })
    return rows


def resolve_against(base_dir, path_text):
    """`path_text` itself when it is absolute, else `base_dir` joined with it; normalised. `base_dir` must be absolute for the result to be independent of the current directory."""
    return os.path.normpath(path_text if os.path.isabs(path_text) else os.path.join(base_dir, path_text))


def choose_rows(rows, only_text):
    """The rows whose label stands in the comma-separated `only_text`, in manifest order; all rows when `only_text` is None. Raises ArgumentError for a label that the manifest does not hold or an empty list."""
    if only_text is None:
        return list(rows)
    wanted = [label for label in only_text.split(",") if label != ""]
    if not wanted:
        raise ArgumentError("--only names no label")
    known = {row["label"] for row in rows}
    absent = [label for label in wanted if label not in known]
    if absent:
        raise ArgumentError("--only names label(s) that the manifest does not hold: %s" % ", ".join(absent))
    wanted_set = set(wanted)
    return [row for row in rows if row["label"] in wanted_set]


def compare_chunk_streams(new_chunks, reference_chunks):
    """Compares two streams of bytes that arrive as chunks of any sizes, holding at most one chunk of each at a time.

    Returns a dictionary: `new_bytes`, `new_sha256`, `reference_bytes`, `reference_sha256`, `identical` (bool), and, when not identical, `first_differing_offset` (0-based offset of the first byte that differs; when one stream is the beginning of the other, the length of the shorter one), `first_differing_line` (1 + the number of line feeds before that offset) and `line_start_offset` (the offset just after the last line feed before that offset, or 0); these three are None when identical. Both streams are read to their ends so that both hashes cover everything. Pure, apart from using up the two iterators it is given.
    """
    new_iterator, reference_iterator = iter(new_chunks), iter(reference_chunks)
    new_hash, reference_hash = hashlib.sha256(), hashlib.sha256()
    new_bytes = reference_bytes = 0
    new_buffer = reference_buffer = b""
    new_done = reference_done = False
    equal_so_far = 0
    line_feeds_before = 0
    line_start_offset = 0
    first_differing_offset = None
    while True:
        if not new_buffer and not new_done:
            chunk = next(new_iterator, None)
            if chunk is None:
                new_done = True
            else:
                new_hash.update(chunk)
                new_bytes += len(chunk)
                new_buffer = chunk
        if not reference_buffer and not reference_done:
            chunk = next(reference_iterator, None)
            if chunk is None:
                reference_done = True
            else:
                reference_hash.update(chunk)
                reference_bytes += len(chunk)
                reference_buffer = chunk
        if first_differing_offset is not None:
            new_buffer = reference_buffer = b""
            if new_done and reference_done:
                break
            continue
        if new_buffer and reference_buffer:
            shared = min(len(new_buffer), len(reference_buffer))
            new_part, reference_part = new_buffer[:shared], reference_buffer[:shared]
            equal = shared if new_part == reference_part else next(index for index in range(shared) if new_part[index] != reference_part[index])
            line_feeds_before += new_part.count(b"\n", 0, equal)
            last_line_feed = new_part.rfind(b"\n", 0, equal)
            if last_line_feed >= 0:
                line_start_offset = equal_so_far + last_line_feed + 1
            if equal < shared:
                first_differing_offset = equal_so_far + equal
            equal_so_far += equal
            new_buffer, reference_buffer = new_buffer[shared:], reference_buffer[shared:]
        elif new_done and reference_done:
            break
        elif (new_buffer and reference_done) or (reference_buffer and new_done):
            first_differing_offset = equal_so_far
    identical = first_differing_offset is None
    return {
        "new_bytes": new_bytes,
        "new_sha256": new_hash.hexdigest(),
        "reference_bytes": reference_bytes,
        "reference_sha256": reference_hash.hexdigest(),
        "identical": identical,
        "first_differing_offset": first_differing_offset,
        "first_differing_line": None if identical else line_feeds_before + 1,
        "line_start_offset": None if identical else line_start_offset,
    }


def line_text_for_the_table(raw_bytes_from_line_start):
    """The line that begins `raw_bytes_from_line_start`, as a cell of the results table: the bytes up to the first line feed (or all of them), decoded as UTF-8 with the replacement character for invalid bytes, cut to the first LINE_CUT_CHARACTERS characters, then tabs replaced by spaces and every other control character (below U+0020, and U+007F) by `\\xNN`."""
    line = raw_bytes_from_line_start.split(b"\n", 1)[0].decode("utf-8", errors="replace")[:LINE_CUT_CHARACTERS]
    return "".join(" " if character == "\t" else ("\\x%02x" % ord(character)) if (ord(character) < 32 or ord(character) == 127) else character for character in line)


def result_row_text(row):
    """One line of the results table (without line end) from a dictionary that holds every name of RESULT_COLUMNS."""
    return "\t".join(str(row[name]) for name in RESULT_COLUMNS)


def counts_of_identical(result_rows):
    """How many rows have `identical` equal to `yes`, `no`, `reference_missing`, as a tuple in that order."""
    values = [row["identical"] for row in result_rows]
    return values.count("yes"), values.count("no"), values.count("reference_missing")


# ---------- input and output ----------

def chunks_of_file(path):
    """Yields the bytes of a file in chunks of CHUNK_BYTES."""
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(CHUNK_BYTES)
            if not chunk:
                return
            yield chunk


def bytes_at(path, offset, count):
    """At most `count` bytes of a file from `offset`."""
    with open(path, "rb") as handle:
        handle.seek(offset)
        return handle.read(count)


def compare_output_with_reference(stdout_path, reference_path):
    """The cells of the results table that the comparison gives, as a dictionary (`stdout_bytes`, `stdout_sha256`, `reference_bytes`, `reference_sha256`, `identical`, `first_differing_line`, `new_line_there`, `reference_line_there`)."""
    if not os.path.isfile(reference_path):
        digest = hashlib.sha256()
        size = 0
        for chunk in chunks_of_file(stdout_path):
            digest.update(chunk)
            size += len(chunk)
        return {"stdout_bytes": size, "stdout_sha256": digest.hexdigest(), "reference_bytes": "", "reference_sha256": "", "identical": "reference_missing", "first_differing_line": "", "new_line_there": "", "reference_line_there": ""}
    comparison = compare_chunk_streams(chunks_of_file(stdout_path), chunks_of_file(reference_path))
    cells = {"stdout_bytes": comparison["new_bytes"], "stdout_sha256": comparison["new_sha256"], "reference_bytes": comparison["reference_bytes"], "reference_sha256": comparison["reference_sha256"], "identical": "yes" if comparison["identical"] else "no", "first_differing_line": "", "new_line_there": "", "reference_line_there": ""}
    if not comparison["identical"]:
        cells["first_differing_line"] = comparison["first_differing_line"]
        cells["new_line_there"] = line_text_for_the_table(bytes_at(stdout_path, comparison["line_start_offset"], LINE_READ_BYTES))
        cells["reference_line_there"] = line_text_for_the_table(bytes_at(reference_path, comparison["line_start_offset"], LINE_READ_BYTES))
    return cells


def memory_limit_in_force(requested_bytes):
    """The address-space limit that a child can be given: `requested_bytes`, or this process's hard limit when that is lower."""
    hard_limit = resource.getrlimit(resource.RLIMIT_AS)[1]
    if hard_limit != resource.RLIM_INFINITY and requested_bytes > hard_limit:
        return hard_limit
    return requested_bytes


def kill_process_group(process_group_id):
    """Sends SIGKILL to a process group that this runner created; a group that is gone already is not an error."""
    try:
        os.killpg(process_group_id, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def start_command(row, stdout_path, stderr_path, working_dir, memory_limit_bytes):
    """Starts the command of one row. Returns a dictionary with the process (or None when it could not be started; the reason is then written to the stderr file), the open handles and the start time. The output files are created new; an existing file raises FileExistsError."""
    stdout_handle = open(stdout_path, "xb")
    stderr_handle = open(stderr_path, "xb")
    stdin_handle = open(row["stdin_file"], "rb") if row["stdin_file"] else None

    def limit_address_space():
        resource.setrlimit(resource.RLIMIT_AS, (memory_limit_bytes, memory_limit_bytes))

    started_at = time.monotonic()
    try:
        process = subprocess.Popen(row["argv"], stdin=stdin_handle if stdin_handle is not None else subprocess.DEVNULL, stdout=stdout_handle, stderr=stderr_handle, cwd=working_dir, start_new_session=True, preexec_fn=limit_address_space)
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        stderr_handle.write(("replay_against_references: the command could not be started: %s: %s\n" % (type(error).__name__, error)).encode("utf-8", errors="replace"))
        process = None
    return {"process": process, "handles": [handle for handle in (stdout_handle, stderr_handle, stdin_handle) if handle is not None], "started_at": started_at}


def run_rows(rows, output_dir, working_dir, jobs, memory_limit_bytes, progress_stream):
    """Runs the commands of `rows`, at most `jobs` at the same time, without threads: one loop starts commands, looks every POLL_SECONDS whether one has ended, and kills the process group of a command whose time is up. Returns a dictionary label -> {`exit_code`, `timed_out`, `seconds`}. At most MAX_JOBS processes and 3 * MAX_JOBS file handles are open at a time."""
    waiting = list(reversed(rows))
    running = {}
    outcomes = {}
    while waiting or running:
        while waiting and len(running) < jobs:
            row = waiting.pop()
            label = row["label"]
            state = start_command(row, os.path.join(output_dir, label + ".stdout.txt"), os.path.join(output_dir, label + ".stderr.txt"), working_dir, memory_limit_bytes)
            if state["process"] is None:
                for handle in state["handles"]:
                    handle.close()
                outcomes[label] = {"exit_code": "not_started", "timed_out": "no", "seconds": 0.0}
                print("not_started\t%s" % label, file=progress_stream, flush=True)
                continue
            state["timeout_seconds"] = row["timeout_seconds"]
            running[label] = state
            print("started\t%s" % label, file=progress_stream, flush=True)
        if running:
            time.sleep(POLL_SECONDS)
        for label in list(running):
            state = running[label]
            process = state["process"]
            exit_code = process.poll()
            timed_out = False
            if exit_code is None and time.monotonic() - state["started_at"] >= state["timeout_seconds"]:
                kill_process_group(process.pid)
                exit_code = process.wait()
                timed_out = True
            if exit_code is None:
                continue
            seconds = time.monotonic() - state["started_at"]
            kill_process_group(process.pid)
            for handle in state["handles"]:
                handle.close()
            del running[label]
            outcomes[label] = {"exit_code": exit_code, "timed_out": "yes" if timed_out else "no", "seconds": seconds}
            print("ended\t%s\t%s\t%s\t%.1f" % (label, exit_code, "timed_out" if timed_out else "not_timed_out", seconds), file=progress_stream, flush=True)
    return outcomes


class Parser(argparse.ArgumentParser):
    """An argument parser whose errors end the program with exit code 3, so that exit code 2 means a manifest error only."""

    def error(self, message):
        self.print_usage(sys.stderr)
        print("argument_error\t%s" % message, file=sys.stderr)
        raise SystemExit(EXIT_ARGUMENT_OR_REFUSAL)


def build_parser():
    parser = Parser(description="Runs the commands of a manifest and compares each standard output byte for byte with a reference file.")
    parser.add_argument("--manifest", required=True, help="TSV with the columns label, argv_json, stdin_path, reference_path, timeout_seconds")
    parser.add_argument("--output-dir", required=True, help="folder for <label>.stdout.txt and <label>.stderr.txt (created when missing; existing files are never overwritten)")
    parser.add_argument("--results", required=True, help="TSV to write (must not exist)")
    parser.add_argument("--define", action="append", default=[], metavar="NAME=VALUE", help="value of the placeholder {NAME}; repeatable")
    parser.add_argument("--base-dir", default=None, help="folder against which relative stdin_path and reference_path are resolved (default: the current directory)")
    parser.add_argument("--only", default=None, metavar="LABEL[,LABEL...]", help="run these labels only")
    parser.add_argument("--jobs", type=int, default=1, help="commands that run at the same time, 1 to %d (default 1)" % MAX_JOBS)
    parser.add_argument("--memory-limit-bytes", type=int, default=DEFAULT_MEMORY_LIMIT_BYTES, help="limit on the address space of each command (default %d)" % DEFAULT_MEMORY_LIMIT_BYTES)
    parser.add_argument("--working-dir", default=None, help="folder in which every command is started (default: --base-dir)")
    return parser


def main(argv=None):
    arguments = build_parser().parse_args(argv)
    try:
        if not (1 <= arguments.jobs <= MAX_JOBS):
            raise ArgumentError("--jobs must be 1 to %d" % MAX_JOBS)
        if arguments.memory_limit_bytes < 1:
            raise ArgumentError("--memory-limit-bytes must be at least 1")
        definitions = parse_definitions(arguments.define)
        base_dir = os.path.abspath(arguments.base_dir if arguments.base_dir is not None else os.getcwd())
        working_dir = os.path.abspath(arguments.working_dir) if arguments.working_dir is not None else base_dir
        for name, folder in (("--base-dir", base_dir), ("--working-dir", working_dir)):
            if not os.path.isdir(folder):
                raise ArgumentError("%s is not a folder: %s" % (name, folder))
        if not os.path.isfile(arguments.manifest):
            raise ArgumentError("--manifest is not a file: %s" % arguments.manifest)
        if os.path.getsize(arguments.manifest) > MAX_MANIFEST_BYTES:
            raise ManifestError("the manifest is larger than %d bytes" % MAX_MANIFEST_BYTES)
        with open(arguments.manifest, "rb") as handle:
            manifest_bytes = handle.read(MAX_MANIFEST_BYTES + 1)
        try:
            manifest_text = manifest_bytes.decode("utf-8")
        except UnicodeDecodeError as error:
            raise ManifestError("the manifest is not UTF-8: %s" % error) from None
        rows = parse_manifest_text(manifest_text, definitions)
        chosen = choose_rows(rows, arguments.only)
        for row in chosen:
            row["stdin_file"] = resolve_against(base_dir, row["stdin_path"]) if row["stdin_path"] else ""
            row["reference_file"] = resolve_against(base_dir, row["reference_path"])
            if row["stdin_file"] and not os.path.isfile(row["stdin_file"]):
                raise ManifestError("label %s: stdin_path is not a file: %s" % (row["label"], row["stdin_file"]))
    except ManifestError as error:
        print("manifest_error\t%s" % error, file=sys.stderr)
        return EXIT_MANIFEST_ERROR
    except ArgumentError as error:
        print("argument_error\t%s" % error, file=sys.stderr)
        return EXIT_ARGUMENT_OR_REFUSAL

    output_dir = os.path.abspath(arguments.output_dir)
    results_path = os.path.abspath(arguments.results)
    existing = [path for path in [results_path] + [os.path.join(output_dir, row["label"] + ending) for row in chosen for ending in (".stdout.txt", ".stderr.txt")] if os.path.lexists(path)]
    if existing:
        for path in existing:
            print("refused_to_overwrite\t%s" % path, file=sys.stderr)
        return EXIT_ARGUMENT_OR_REFUSAL
    os.makedirs(output_dir, exist_ok=True)

    memory_limit_bytes = memory_limit_in_force(arguments.memory_limit_bytes)
    if memory_limit_bytes != arguments.memory_limit_bytes:
        print("memory_limit_bytes_lowered_to_the_hard_limit\t%d" % memory_limit_bytes, file=sys.stderr)

    outcomes = run_rows(chosen, output_dir, working_dir, arguments.jobs, memory_limit_bytes, sys.stderr)

    result_rows = []
    with open(results_path, "x", encoding="utf-8", newline="") as results:
        results.write("\t".join(RESULT_COLUMNS) + "\n")
        for row in chosen:
            label = row["label"]
            outcome = outcomes[label]
            cells = compare_output_with_reference(os.path.join(output_dir, label + ".stdout.txt"), row["reference_file"])
            cells.update({"label": label, "exit_code": outcome["exit_code"], "timed_out": outcome["timed_out"], "seconds": "%.1f" % outcome["seconds"], "stderr_bytes": os.path.getsize(os.path.join(output_dir, label + ".stderr.txt"))})
            results.write(result_row_text(cells) + "\n")
            result_rows.append({"label": label, "identical": cells["identical"], "exit_code": cells["exit_code"], "seconds": cells["seconds"]})
    for row in result_rows:
        print("%s\t%s\t%s\t%s" % (row["label"], row["identical"], row["exit_code"], row["seconds"]))
    yes, no, reference_missing = counts_of_identical(result_rows)
    print("identical_counts\tyes\t%d\tno\t%d\treference_missing\t%d" % (yes, no, reference_missing))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
