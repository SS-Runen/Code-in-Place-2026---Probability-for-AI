"""Blocks of lines of the spot-check order that ran under one prompt template, one task file and one effort setting.

Written by the AI (Claude Opus 5.5) on 2026-11-27, after the helper agent's timeline (gap G2: no file holds the prompts) showed
that the prompts can be told apart only from the transcripts. A block is a run of launches with the same prompt template
(company number and line replaced by placeholders, see agent_launches_from_transcripts.py), in time order.

Reads: <this folder>/agent launches from transcripts.tsv; the order file of the spot checks.
Writes: one tab-separated file (--out), refusing to replace it unless --overwrite is given. Prints "label | number" lines.
Columns: template_id, task_file, effort values, launches, first and last launch time, smallest and largest order line, and
the lines in the block (ranges), so that each answer line of the run can be tied to its prompt version.
"""

import argparse
import csv
import os
import sys


def ranges(numbers):
    """Return a compact text of sorted integers as ranges, for example '2, 20, 31-34'."""
    numbers = sorted(set(numbers))
    parts, start, previous = [], None, None
    for n in numbers:
        if start is None:
            start = previous = n
        elif n == previous + 1:
            previous = n
        else:
            parts.append(f"{start}-{previous}" if start != previous else f"{start}")
            start = previous = n
    if start is not None:
        parts.append(f"{start}-{previous}" if start != previous else f"{start}")
    return ", ".join(parts)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--launches", required=True)
    parser.add_argument("--order", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args(argv)
    if os.path.exists(arguments.out) and not arguments.overwrite:
        sys.exit(f"refused: {arguments.out} exists; give --overwrite to replace it")
    order = [line.strip() for line in open(arguments.order, encoding="utf-8") if line.strip()]
    line_of = {company: number for number, company in enumerate(order, 1)}
    blocks = {}
    with open(arguments.launches, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["kind"] != "launch" or row["task_file"][:2] not in ("v1", "v2", "v3") or row["company"] not in line_of:
                continue
            block = blocks.setdefault(row["template_id"], {"task_file": row["task_file"], "efforts": set(), "times": [], "lines": []})
            block["efforts"].add(row["effort"])
            block["times"].append(row["time"])
            block["lines"].append(line_of[row["company"]])
    columns = ["template_id", "task_file", "effort", "launches", "first_launch", "last_launch", "lines"]
    with open(arguments.out, "w", encoding="utf-8") as out:
        out.write("\t".join(columns) + "\n")
        for key, block in sorted(blocks.items(), key=lambda item: min(item[1]["times"])):
            out.write("\t".join([key, block["task_file"], ", ".join(sorted(block["efforts"])), str(len(block["times"])),
                                 min(block["times"]), max(block["times"]), ranges(block["lines"])]) + "\n")
    print(f"prompt templates of spot-check launches of the run | {len(blocks)}")
    print(f"launches | {sum(len(b['times']) for b in blocks.values())}")


if __name__ == "__main__":
    main(sys.argv[1:])
