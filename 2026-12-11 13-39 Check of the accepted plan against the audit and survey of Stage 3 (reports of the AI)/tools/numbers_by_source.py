"""Lists the numbers that stand in a document and says, for each, in which reference files the same number also stands and whether an inventory table quotes it.

Use: a plan or report states many numbers. Some are backed by a saved program output, some were copied from an earlier text, some stand nowhere else. This program finds every number of the document by fixed steps and looks each one up in the reference files given (for example saved outputs of check programs, an earlier version of the text, a parameters file). It can also say whether an inventory table (one row per claim, with a line number and a quoted piece of that line) covers the number. It changes no input file.

Written by the AI (Claude Fable 5.2, main conversation) on 2026-12-11 for the review of the numbers of the accepted data collection plan. Reusable: any text document, any reference files, any inventory tables.

Run:
  python -I -B numbers_by_source.py --document D --reference NAME=PATH [--reference NAME=PATH ...]
      [--inventory PATH ...] [--line-column line] [--quote-column quote]
      [--skip-pattern REGEX ...] [--first-line N] [--last-line N] --output OUT.tsv [--overwrite]

What counts as a number: digits with optional thousands commas (1,439), an optional decimal part (0.0588), an optional exponent (1e-9), and an optional ending %, x, th, st, nd or rd. Before numbers are looked for, every match of a skip pattern is blanked. Two skip patterns are always applied: ISO dates and year-months (2026-12-10, 2018-12) and clock times (13:32:06). Further ones are given with --skip-pattern (for example identifiers such as G1-05 or the words "log entry 123").

How a number is looked up in a reference file (the columns named after the references):
  same      the reference holds a number of equal value (0.20 equals 0.2; 12,880 equals 12880);
  scaled    the reference holds the value divided or multiplied by 100 (78.4% against 0.784);
  rounded   the reference holds a number with more decimals that rounds (half up) to the document's number, directly or after the scaling by 100; this is tried only for numbers of at least two significant digits;
  (empty)   none of these.
The column `strength` says `strong` for a number of at least three significant digits and `weak` otherwise. A weak number (30, 0.2, 5%) stands in almost every text, so finding it in a reference shows nothing.

Output: a tab-separated table, one row per number found: line, token, value, strength, context, one column per reference, found_in_any_reference (yes or no), in_inventory (yes, no, or empty when no inventory was given). The program prints counts only (labels and data).
Exit code 0: the table was written. 2: an input cannot be read, or the output exists and --overwrite was not given.
"""
import argparse
import csv
import re
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

MAX_INPUT_BYTES = 50_000_000  # an input larger than this is refused, so memory use stays bounded
ALWAYS_SKIPPED = (r"\b\d{4}-\d{2}(?:-\d{2})?\b", r"\b\d{1,2}:\d{2}(?::\d{2})?\b")
NUMBER = re.compile(r"(?<![\w.])(?P<digits>(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?)(?P<suffix>%|x|th|st|nd|rd)?(?![\w])")


def blank_skipped(text, skip_patterns):
    """Returns the text with every match of every skip pattern replaced by spaces of the same length, so that positions stay the same. Pure function."""
    result = text
    for pattern in skip_patterns:
        result = re.sub(pattern, lambda match: " " * len(match.group(0)), result)
    return result


def numbers_of_line(line_text, skip_patterns):
    """Returns the numbers of one line as a list of dicts: token (as written, with its ending), value (Decimal), decimals (digits after the point as written), start, end. Pure function."""
    blanked = blank_skipped(line_text, skip_patterns)
    found = []
    for match in NUMBER.finditer(blanked):
        digits = match.group("digits").replace(",", "")
        try:
            value = Decimal(digits)
        except InvalidOperation:
            continue
        mantissa = re.split(r"[eE]", digits)[0]
        decimals = len(mantissa.split(".")[1]) if "." in mantissa else 0
        found.append({"token": match.group(0), "value": value, "decimals": decimals, "start": match.start(), "end": match.end()})
    return found


def significant_digits(value):
    """Returns the number of significant digits of a Decimal after trailing zeros are dropped (0.20 has 1, 12880 has 4, 0.0588 has 3, 0 has 0). Pure function."""
    if value == 0:
        return 0
    return len(value.normalize().as_tuple().digits)


def value_text(value):
    """Returns a Decimal as plain text without exponent and without trailing zeros (0.20 gives 0.2). Pure function."""
    normal = value.normalize()
    text = format(normal, "f")
    return text


def look_up(value, decimals, reference_numbers):
    """Says how a number stands in a reference: 'same', 'scaled', 'rounded' or ''. `reference_numbers` is a list of (Decimal value, decimals as written). Pure function."""
    values = {entry[0] for entry in reference_numbers}
    if value in values:
        return "same"
    hundred = Decimal(100)
    if (value / hundred) in values or (value * hundred) in values:
        return "scaled"
    if significant_digits(value) >= 2:
        step = Decimal(1).scaleb(-decimals)
        for reference_value, reference_decimals in reference_numbers:
            for candidate, candidate_decimals in ((reference_value, reference_decimals), (reference_value * hundred, max(reference_decimals - 2, 0)), (reference_value / hundred, reference_decimals + 2)):
                if candidate_decimals > decimals and candidate.quantize(step, rounding=ROUND_HALF_UP) == value:
                    return "rounded"
    return ""


def read_text_bounded(path):
    """Reads a text file of at most MAX_INPUT_BYTES bytes as UTF-8 (undecodable bytes are replaced). Raises ValueError for a larger file."""
    size = Path(path).stat().st_size
    if size > MAX_INPUT_BYTES:
        raise ValueError(f"{path}: {size} bytes is more than the limit of {MAX_INPUT_BYTES} bytes")
    return Path(path).read_text(encoding="utf-8", errors="replace")


def numbers_of_text(text, skip_patterns):
    """Returns the list of (value, decimals) of all numbers of a text. Pure function."""
    collected = []
    for line in text.split("\n"):
        for entry in numbers_of_line(line, skip_patterns):
            collected.append((entry["value"], entry["decimals"]))
    return collected


def inventory_quotes_by_line(inventory_text, line_column, quote_column):
    """Returns a dict from line number to the list of quoted pieces that an inventory table cites for that line. Pure function."""
    quotes = {}
    for row in csv.DictReader(inventory_text.split("\n"), delimiter="\t", quoting=csv.QUOTE_NONE):
        try:
            number = int((row.get(line_column) or "").strip())
        except ValueError:
            continue
        quotes.setdefault(number, []).append(row.get(quote_column) or "")
    return quotes


def build_rows(document_text, references, inventories, skip_patterns, first_line, last_line):
    """Returns (header, rows). `references` is a list of (name, list of (value, decimals)); `inventories` is a list of dicts from line number to quotes (may be empty). Pure function."""
    lines = document_text.split("\n")
    header = ["line", "token", "value", "strength", "context"] + [name for name, _ in references] + ["found_in_any_reference", "in_inventory"]
    rows = []
    for number, line in enumerate(lines, start=1):
        if number < first_line or (last_line and number > last_line):
            continue
        for entry in numbers_of_line(line, skip_patterns):
            strength = "strong" if significant_digits(entry["value"]) >= 3 else "weak"
            context = line[max(0, entry["start"] - 45):entry["end"] + 45].replace("\t", " ")
            found = [look_up(entry["value"], entry["decimals"], numbers) for _, numbers in references]
            covered = ""
            if inventories:
                covered = "no"
                for quotes in inventories:
                    if any(entry["token"] in quote or entry["token"].rstrip("%xthsnrd") in quote for quote in quotes.get(number, [])):
                        covered = "yes"
                        break
            rows.append([str(number), entry["token"], value_text(entry["value"]), strength, context] + found + ["yes" if any(found) else "no", covered])
    return header, rows


def main(argv=None):
    parser = argparse.ArgumentParser(description="List the numbers of a document and where else each stands.")
    parser.add_argument("--document", required=True)
    parser.add_argument("--reference", action="append", default=[], help="NAME=PATH; may be given several times")
    parser.add_argument("--inventory", action="append", default=[])
    parser.add_argument("--line-column", default="line")
    parser.add_argument("--quote-column", default="quote")
    parser.add_argument("--skip-pattern", action="append", default=[])
    parser.add_argument("--first-line", type=int, default=1)
    parser.add_argument("--last-line", type=int, default=0)
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    skip_patterns = list(ALWAYS_SKIPPED) + list(args.skip_pattern)
    if Path(args.output).exists() and not args.overwrite:
        print(f"refused\toutput exists; pass --overwrite to replace it\t{args.output}")
        return 2
    try:
        document_text = read_text_bounded(args.document)
        references = []
        for item in args.reference:
            name, _, path = item.partition("=")
            references.append((name, numbers_of_text(read_text_bounded(path), skip_patterns)))
        inventories = [inventory_quotes_by_line(read_text_bounded(path), args.line_column, args.quote_column) for path in args.inventory]
    except (OSError, ValueError) as problem:
        print(f"cannot_read\t{problem}")
        return 2
    header, rows = build_rows(document_text, references, inventories, skip_patterns, args.first_line, args.last_line)
    with open(args.output, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    strong = [row for row in rows if row[3] == "strong"]
    any_column = header.index("found_in_any_reference")
    inventory_column = header.index("in_inventory")
    print(f"numbers_found\t{len(rows)}")
    print(f"strong_numbers\t{len(strong)}")
    for position, (name, _) in enumerate(references):
        column = 5 + position
        print(f"strong_numbers_found_in\t{name}\t{sum(1 for row in strong if row[column])}")
    print(f"strong_numbers_in_no_reference\t{sum(1 for row in strong if row[any_column] == 'no')}")
    if inventories:
        print(f"strong_numbers_not_in_an_inventory_quote\t{sum(1 for row in strong if row[inventory_column] == 'no')}")
    print(f"written\t{args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
