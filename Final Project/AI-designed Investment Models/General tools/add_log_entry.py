#!/usr/bin/env python3
"""Appends one entry to the numbered record of `AI use and decision record.md`, with the time taken from the system clock at the moment of writing.

Written by the AI (Claude Fable 5.2) on 2026-11-26 on two rules of the student of that day: logs are never edited, only added to (decision record, entry 267), and no time is written down for an action not yet done; the time of a log entry is the system time when the entry is made (entry 270).

Use: add_log_entry.py --who "AI" --kind "action" --weight C --rests-on "261" --text-file <file with the entry's text, one paragraph>
For a message of the student, --time-of-message "07:35:27" may be given: the time the app recorded for the message, read from the copy of the messages; the entry then shows that time and the time of logging.
The program only inserts a new row after the last numbered row; it changes no existing line. It prints the number given. A "|" in the text is written as "\\|".
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

RECORD = Path(__file__).resolve().parent.parent / "AI use and decision record.md"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--who", required=True)
    parser.add_argument("--kind", required=True)
    parser.add_argument("--weight", required=True, choices=["A", "B", "C"])
    parser.add_argument("--rests-on", default="")
    parser.add_argument("--text-file", required=True)
    parser.add_argument("--time-of-message", default="")
    arguments = parser.parse_args()
    text = " ".join(Path(arguments.text_file).read_text(encoding="utf-8").split())
    text = re.sub(r"(?<!\\)\|", r"\\|", text)
    lines = RECORD.read_text(encoding="utf-8").split("\n")
    numbered = [(index, int(match.group(1))) for index, line in enumerate(lines) if (match := re.match(r"\| (\d+) \|", line))]
    last_index, last_number = max(numbered, key=lambda pair: pair[1])
    now = time.strftime("%H:%M:%S (%Y-%m-%d)")
    moment = f"message at {arguments.time_of_message}; logged {now}" if arguments.time_of_message else now
    lines.insert(last_index + 1, f"| {last_number + 1} | {moment} | {arguments.who} | {arguments.kind} | {arguments.weight} | {text} | {arguments.rests_on} |")
    RECORD.write_text("\n".join(lines), encoding="utf-8")
    print(f"entry | {last_number + 1} | {moment}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
