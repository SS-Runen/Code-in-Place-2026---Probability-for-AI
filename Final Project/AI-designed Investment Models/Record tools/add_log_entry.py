"""Adds one entry to the log of analysis and data processing decisions of the final project.

Written by the AI (Claude Fable 5.2) on 2026-12-07.

What the program does, in this order:
1. It reads the log line by line and finds the highest entry number in the table at the end of the log.
2. It reads the clock of this computer.
3. It appends one line to the log: the next entry number, the clock time of step 2, and the columns given on the command line.

The program only appends. It never changes or removes a line that is already in the log, and it writes to no other file. A mistake in an entry is corrected by adding a new entry of the kind "corrected" that names the earlier entry.

Nobody types the logging time: step 2 reads it. The time at which the student sent a message is a different thing: it is copied from the session transcript and handed over with --message-sent-at.

Usage, from any folder:

    python -I -B "Record tools/add_log_entry.py" --log "<path of the log>" --who AI --kind did --what-file "<path of a text file that holds the entry's text>"

    --log               path of the log file
    --who               Student or AI
    --kind              for Student: ordered, decided, did, informed, asked, corrected
                        for AI: did, analyzed, suggested, asked, informed, corrected
    --what              the entry's text, or
    --what-file         a text file whose whole content is the entry's text
    --big-decision      optional; one of: question, guess, model, locked test set, meaning of results
    --message-sent-at   optional; the time at which the student's message was sent, copied from the session transcript
    --rests-on          optional; numbers of earlier entries that this entry rests on, for example "2, 3"
    --dry-run           print the line that would be written and write nothing

In the entry's text, every run of spaces, tabs and line breaks becomes one space, and a vertical bar gets a backslash in front of it, so that the entry stays one line of a Markdown table.

Printed output on success: three lines, each a label and a value separated by a tab: entry_number, logged_at, log_file. With --dry-run a fourth label, line_not_written, carries the line. When the program refuses to write, it prints "refused" and the reason to the error stream and ends with code 2. A warning does not stop the program.

Memory: the log is read one line at a time, and a line longer than LONGEST_LOG_LINE_READ_IN_CHARACTERS stops the program, so memory use does not grow with the size of the log. The entry's text is limited to LONGEST_ENTRY_TEXT_IN_CHARACTERS.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

WHO_VALUES = ("Student", "AI")
KINDS_BY_WHO = {
    "Student": ("ordered", "decided", "did", "informed", "asked", "corrected"),
    "AI": ("did", "analyzed", "suggested", "asked", "informed", "corrected"),
}
BIG_DECISIONS = ("question", "guess", "model", "locked test set", "meaning of results")
TABLE_HEADER_BEGINNING = "| # |"
LONGEST_ENTRY_TEXT_IN_CHARACTERS = 20_000
LONGEST_LOG_LINE_READ_IN_CHARACTERS = 100_000
ENTRY_LINE_PATTERN = re.compile(r"^\|\s*(\d+)\s*\|")
BAR_WITHOUT_BACKSLASH_PATTERN = re.compile(r"(?<!\\)\|")
RESTS_ON_PATTERN = re.compile(r"^\d+(\s*,\s*\d+)*$")
LOGGING_TIME_FORMAT = "%Y-%m-%d %H:%M:%S %z"


class EntryRefused(Exception):
    """Raised when the entry cannot be written. Its text says why."""


def one_line_cell_text(text):
    """Returns `text` as the content of one table cell: every run of spaces, tabs and line breaks becomes one space, spaces at both ends are dropped, and every vertical bar that has no backslash in front of it gets one. Pure function."""
    joined = " ".join(text.split())
    return BAR_WITHOUT_BACKSLASH_PATTERN.sub(r"\\|", joined)


def facts_about_log_lines(lines):
    """Reads the lines of a log once and returns what is needed to add an entry. `lines` is any iterable of text lines with their line endings; one line is held at a time. Pure function.

    Returned dictionary:
      table_header_found              True when a line begins with the table's header
      highest_entry_number            the highest number among lines of the form "| 12 | ...", 0 when there is none
      count_of_entry_lines            how many such lines there are
      numbers_run_from_one_in_order   True when the entry lines carry the numbers 1, 2, 3, ... in this order
      last_line_is_a_table_line       True when the last line of the log begins with a vertical bar
      last_line_ends_with_line_break  True when the last line ends with a line break
    """
    table_header_found = False
    highest_entry_number = 0
    count_of_entry_lines = 0
    numbers_run_from_one_in_order = True
    last_line = ""
    for line in lines:
        if line.startswith(TABLE_HEADER_BEGINNING):
            table_header_found = True
        match = ENTRY_LINE_PATTERN.match(line)
        if match:
            number = int(match.group(1))
            count_of_entry_lines += 1
            if number != count_of_entry_lines:
                numbers_run_from_one_in_order = False
            if number > highest_entry_number:
                highest_entry_number = number
        last_line = line
    return {
        "table_header_found": table_header_found,
        "highest_entry_number": highest_entry_number,
        "count_of_entry_lines": count_of_entry_lines,
        "numbers_run_from_one_in_order": numbers_run_from_one_in_order,
        "last_line_is_a_table_line": last_line.startswith("|"),
        "last_line_ends_with_line_break": last_line.endswith("\n"),
    }


def reasons_to_refuse(who, kind, big_decision, what_cell, message_sent_at_cell, rests_on, facts):
    """Returns the list of reasons why this entry must not be written; an empty list means that it may be written. `what_cell` and `message_sent_at_cell` are the texts after one_line_cell_text; `facts` is the dictionary of facts_about_log_lines. Pure function."""
    reasons = []
    if who not in WHO_VALUES:
        reasons.append(f"--who must be one of {', '.join(WHO_VALUES)}; got {who!r}")
    elif kind not in KINDS_BY_WHO[who]:
        reasons.append(f"--kind for {who} must be one of {', '.join(KINDS_BY_WHO[who])}; got {kind!r}")
    if big_decision and big_decision not in BIG_DECISIONS:
        reasons.append(f"--big-decision must be one of {', '.join(BIG_DECISIONS)}; got {big_decision!r}")
    if not what_cell:
        reasons.append("the entry's text is empty")
    if len(what_cell) > LONGEST_ENTRY_TEXT_IN_CHARACTERS:
        reasons.append(f"the entry's text has {len(what_cell)} characters; the limit is {LONGEST_ENTRY_TEXT_IN_CHARACTERS}")
    if len(message_sent_at_cell) > 200:
        reasons.append(f"--message-sent-at has {len(message_sent_at_cell)} characters; the limit is 200")
    if rests_on:
        if not RESTS_ON_PATTERN.match(rests_on):
            reasons.append(f"--rests-on must be entry numbers separated by commas; got {rests_on!r}")
        else:
            for part in rests_on.split(","):
                number = int(part)
                if number < 1 or number > facts["highest_entry_number"]:
                    reasons.append(f"--rests-on names entry {number}, which is not an earlier entry of the log (the highest entry number is {facts['highest_entry_number']})")
    if not facts["table_header_found"]:
        reasons.append(f"the log has no line that begins with {TABLE_HEADER_BEGINNING!r}, so it does not hold the table of entries")
    elif not facts["last_line_is_a_table_line"]:
        reasons.append("the last line of the log is not a line of the table; a line added now would stand apart from the table")
    return reasons


def format_entry_line(number, logged_at, who, kind, big_decision, what_cell, message_sent_at_cell, rests_on):
    """Returns the table line of one entry, with its line break. Pure function."""
    cells = [str(number), logged_at, who, kind, big_decision, what_cell, message_sent_at_cell, rests_on]
    return "| " + " | ".join(cells) + " |\n"


def lines_of_text_file(path, longest_line_in_characters):
    """Yields the lines of a text file one at a time. Raises EntryRefused when a line is longer than the limit, so that no line of unknown size is held in memory."""
    with open(path, "r", encoding="utf-8", newline="") as handle:
        while True:
            line = handle.readline(longest_line_in_characters + 1)
            if not line:
                return
            if len(line) > longest_line_in_characters:
                raise EntryRefused(f"a line of {path} is longer than {longest_line_in_characters} characters; the program does not read on")
            yield line


def text_of_what_file(path):
    """Returns the content of the file that holds the entry's text. Reads at most a fixed number of characters; raises EntryRefused when the file holds more."""
    most_characters_read = 4 * LONGEST_ENTRY_TEXT_IN_CHARACTERS
    with open(path, "r", encoding="utf-8") as handle:
        text = handle.read(most_characters_read + 1)
    if len(text) > most_characters_read:
        raise EntryRefused(f"{path} holds more than {most_characters_read} characters")
    return text


def clock_time_now():
    """Reads this computer's clock and returns the local time with its offset from UTC, as text."""
    return datetime.datetime.now().astimezone().strftime(LOGGING_TIME_FORMAT)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Adds one entry to the log of analysis and data processing decisions. It only appends.")
    parser.add_argument("--log", required=True)
    parser.add_argument("--who", required=True)
    parser.add_argument("--kind", required=True)
    text_source = parser.add_mutually_exclusive_group(required=True)
    text_source.add_argument("--what")
    text_source.add_argument("--what-file")
    parser.add_argument("--big-decision", default="")
    parser.add_argument("--message-sent-at", default="")
    parser.add_argument("--rests-on", default="")
    parser.add_argument("--dry-run", action="store_true")
    arguments = parser.parse_args(argv)

    try:
        log_path = Path(arguments.log)
        if not log_path.is_file():
            raise EntryRefused(f"there is no file {log_path}")
        what_text = arguments.what if arguments.what is not None else text_of_what_file(arguments.what_file)
        what_cell = one_line_cell_text(what_text)
        message_sent_at_cell = one_line_cell_text(arguments.message_sent_at)
        rests_on = arguments.rests_on.strip()
        big_decision = arguments.big_decision.strip()
        facts = facts_about_log_lines(lines_of_text_file(log_path, LONGEST_LOG_LINE_READ_IN_CHARACTERS))
        reasons = reasons_to_refuse(arguments.who, arguments.kind, big_decision, what_cell, message_sent_at_cell, rests_on, facts)
        if reasons:
            raise EntryRefused("; ".join(reasons))
    except (EntryRefused, OSError, UnicodeDecodeError) as refusal:
        print(f"refused\t{refusal}", file=sys.stderr)
        return 2

    if not facts["numbers_run_from_one_in_order"]:
        print(f"warning\tthe entry lines of the log do not carry the numbers 1, 2, 3, ... in this order ({facts['count_of_entry_lines']} entry lines, highest number {facts['highest_entry_number']}); the new entry gets the highest number plus one", file=sys.stderr)

    number = facts["highest_entry_number"] + 1
    logged_at = clock_time_now()
    line = format_entry_line(number, logged_at, arguments.who, arguments.kind, big_decision, what_cell, message_sent_at_cell, rests_on)

    if not arguments.dry_run:
        with open(log_path, "a", encoding="utf-8", newline="") as handle:
            if not facts["last_line_ends_with_line_break"]:
                handle.write("\n")
            handle.write(line)

    print(f"entry_number\t{number}")
    print(f"logged_at\t{logged_at}")
    print(f"log_file\t{log_path.resolve()}")
    if arguments.dry_run:
        print(f"line_not_written\t{line}", end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
