"""Reads, from the AA-Briefcase page of Artificial Analysis as fetched, the Elo rating and its interval for every row (model and effort level) of the table of models, and writes them as one table.

Written by the AI (Claude Fable 5.2) on 2026-12-07. The table it writes is read by `rows_equal_to_best.py` (in this folder), which needs a spread for the Elo rating.

What the page gives: an array named "models" of records with the fields "name" (for example "Claude Fable 5.2 (Max, Default Fallback)"), "elo" and "confidenceInterval" (a text such as "-10 / +12"). The page's own text calls the bounds those of a 95% confidence interval. This program copies the three values and computes nothing. It reads the two numbers of the interval text as the distance, in Elo points, from the rating down to the lower end and up to the upper end.

Usage (Python 3.8 or later):

    python -I -B briefcase_elo_intervals.py --tool-folder "<folder that holds aa_embedded_data.py>" --table "<table of models.tsv>" --output "<new table.tsv>" "<body of the AA-Briefcase page>"

It writes one line per row of the table of models, in that table's order, with the columns model, effort, briefcase_elo, interval_95_below_elo_points, interval_95_above_elo_points, name_on_the_page. It refuses to write when the output file exists.

It stops, and writes nothing, when a row of the table has no record on the page, when two records on the page fit one row, when an interval text has another form than "-N / +N", or when the Elo of the page differs from the column briefcase_elo of the table by more than 0.051 (the table holds one decimal).

Printed output: one line with the number of lines written, the number of records in the page's array, and the name of the output file.

Exit codes: 0 done; 2 stopped.

Memory: the body is read whole and refused above MOST_BYTES_OF_THE_BODY bytes; the table of models is refused above MOST_ROWS_READ rows.
"""
import argparse
import csv
import importlib.util
import re
import sys
from pathlib import Path

MOST_ROWS_READ = 1_000
MOST_BYTES_OF_THE_BODY = 40_000_000
NAME_PATTERN = re.compile(r"^(?P<model>.+?) \((?P<effort>[A-Za-z]+)(?:, [^()]*)?\)$")
INTERVAL_PATTERN = re.compile(r"^-(?P<below>\d+(?:\.\d+)?) / \+(?P<above>\d+(?:\.\d+)?)$")


class Stopped(Exception):
    """Raised with the reason when the input cannot be used."""


def model_and_effort_of_name(name):
    """Returns (model, effort in lower case) of a name such as "Claude Fable 5.2 (Max, Default Fallback)", or None when the name has another form. Pure function."""
    match = NAME_PATTERN.match(name) if isinstance(name, str) else None
    return None if match is None else (match.group("model"), match.group("effort").lower())


def distances_of_interval_text(text):
    """Returns (distance below, distance above) of a text such as "-10 / +12", or None when the text has another form. Pure function."""
    match = INTERVAL_PATTERN.match(text.strip()) if isinstance(text, str) else None
    return None if match is None else (float(match.group("below")), float(match.group("above")))


def interval_lines(table_rows, records):
    """Returns the output lines (lists of six texts) for the rows of the table of models, from the records of the page's array "models". Pure function."""
    by_row = {}
    for record in records:
        key = model_and_effort_of_name(record.get("name"))
        if key is not None:
            by_row.setdefault(key, []).append(record)
    lines = []
    for row in table_rows:
        key = (row["model"], row["effort"])
        found = by_row.get(key, [])
        if len(found) != 1:
            raise Stopped(f"{len(found)} records on the page fit the row {key[0]} {key[1]}; exactly 1 is needed")
        record = found[0]
        elo = record.get("elo")
        if not isinstance(elo, (int, float)) or isinstance(elo, bool):
            raise Stopped(f"the record {record.get('name')} has no number as Elo")
        distances = distances_of_interval_text(record.get("confidenceInterval"))
        if distances is None:
            raise Stopped(f"the record {record.get('name')} has an interval text of another form: {record.get('confidenceInterval')!r}")
        try:
            elo_of_table = float(row["briefcase_elo"])
        except (TypeError, ValueError):
            raise Stopped(f"the table of models has no number in briefcase_elo for {key[0]} {key[1]}") from None
        if abs(elo_of_table - elo) > 0.051:
            raise Stopped(f"the Elo of {key[0]} {key[1]} differs: {elo_of_table} in the table of models, {elo} on the page")
        lines.append([key[0], key[1], f"{elo:.2f}", f"{distances[0]:g}", f"{distances[1]:g}", record["name"]])
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description="Writes the Elo rating and its 95% interval of the AA-Briefcase page for every row of the table of models.")
    parser.add_argument("--tool-folder", required=True)
    parser.add_argument("--table", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("body")
    arguments = parser.parse_args(argv)
    try:
        tool_path = Path(arguments.tool_folder) / "aa_embedded_data.py"
        if not tool_path.is_file():
            raise Stopped(f"no aa_embedded_data.py in {arguments.tool_folder}")
        specification = importlib.util.spec_from_file_location("aa_embedded_data", tool_path)
        tool = importlib.util.module_from_spec(specification)
        specification.loader.exec_module(tool)
        output_path = Path(arguments.output)
        if output_path.exists():
            raise Stopped(f"the output file exists; this program does not overwrite: {arguments.output}")
        table_path = Path(arguments.table)
        if not table_path.is_file():
            raise Stopped(f"the table of models is no file: {arguments.table}")
        table_rows = []
        with open(table_path, encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            missing = [column for column in ("model", "effort", "briefcase_elo") if column not in (reader.fieldnames or [])]
            if missing:
                raise Stopped(f"the table of models lacks the columns: {', '.join(missing)}")
            for row in reader:
                table_rows.append(row)
                if len(table_rows) > MOST_ROWS_READ:
                    raise Stopped(f"the table of models has more than {MOST_ROWS_READ} rows")
        body_path = Path(arguments.body)
        if not body_path.is_file():
            raise Stopped(f"the body is no file: {arguments.body}")
        if body_path.stat().st_size > MOST_BYTES_OF_THE_BODY:
            raise Stopped(f"the body has more than {MOST_BYTES_OF_THE_BODY} bytes")
        joined = tool.joined_text_of_page(body_path.read_text(encoding="utf-8", errors="replace"))
        records = None
        for name, _start, value in tool.named_arrays(joined):
            if name == "models" and all("elo" in item and "confidenceInterval" in item for item in value):
                records = value
                break
        if records is None:
            raise Stopped("the page has no array \"models\" whose records carry elo and confidenceInterval")
        lines = interval_lines(table_rows, records)
        with open(output_path, "x", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow(["model", "effort", "briefcase_elo", "interval_95_below_elo_points", "interval_95_above_elo_points", "name_on_the_page"])
            writer.writerows(lines)
        print(f"lines_written\t{len(lines)}\trecords_in_the_array\t{len(records)}\t{output_path.name}")
        return 0
    except Stopped as reason:
        print(f"stopped\t{reason}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
