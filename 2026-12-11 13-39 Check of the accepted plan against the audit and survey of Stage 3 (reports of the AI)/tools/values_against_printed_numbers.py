"""For every value of a table (for example a second, blind derivation), finds the numbers printed in one or more text files (a saved program output, a plan) that equal it after rounding, and prints one line per value with the best match in each text. It reads only and writes nothing but its printed table.

Written by the AI (Claude Fable 5.2) on 2026-12-11. It decides nothing about meaning: an equal number on a line is evidence that the same quantity was printed there only when the line is about that quantity, which the reader checks from the line number. Small whole numbers match many lines by chance; the column of decimals compared shows how strong a match is.

The rule of a match. A value written with dv decimals and a printed number written with dt decimals are compared at min(dv, dt) decimals: both are rounded to that many decimals (half up and half to even are both accepted) and must then be equal. Thousands separators (1,439) are removed. Signs are not compared (a minus sign in running text cannot be told from a hyphen). A printed number followed by % is also compared after division by 100. A value that is not a plain number (a formula) is reported as not_a_number.

Usage:
  python -I -B values_against_printed_numbers.py --values TABLE.tsv [--value-column value] [--label-columns problem,quantity] --text NAME=PATH [--text NAME=PATH ...] [--only-unmatched]
Output columns: the label columns, value, then per text: NAME_decimals_compared (of the best match; "none" when no number matches; "full" is added when it equals the decimals of the value), NAME_matches (number of printed numbers that match at that many decimals), NAME_first_lines (up to three line numbers).
"""
import argparse
import csv
import re
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN, ROUND_HALF_UP

MAX_FILE_BYTES = 50_000_000
NUMBER = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(%?)")
PLAIN_VALUE = re.compile(r"^[-+]?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)$")


def decimals_of(text):
    """Number of digits after the decimal point in a number written as text. Pure function."""
    return len(text.split(".", 1)[1]) if "." in text else 0


def parse_value(text):
    """'0.4540' -> (Decimal('0.4540'), 4); a formula or empty text -> None. The sign is dropped. Pure function."""
    cleaned = text.strip()
    found = PLAIN_VALUE.match(cleaned)
    if not found:
        return None
    digits = found.group(1).replace(",", "")
    try:
        return Decimal(digits), decimals_of(digits)
    except InvalidOperation:
        return None


def printed_numbers(line):
    """All numbers printed on one line as (Decimal, decimals); a number followed by % is given a second time divided by 100. Pure function."""
    out = []
    for found in NUMBER.finditer(line):
        digits = found.group(1).replace(",", "")
        number, decimals = Decimal(digits), decimals_of(digits)
        out.append((number, decimals))
        if found.group(2):
            out.append((number / Decimal(100), decimals + 2))
    return out


def equal_after_rounding(value, value_decimals, number, number_decimals):
    """Returns the number of decimals compared when value and number are equal at min(decimals), else None. Pure function."""
    compared = min(value_decimals, number_decimals)
    step = Decimal(1).scaleb(-compared)
    for mode in (ROUND_HALF_UP, ROUND_HALF_EVEN):
        if value.quantize(step, rounding=mode) == number.quantize(step, rounding=mode):
            return compared
    return None


def best_match(value, value_decimals, lines):
    """Over all printed numbers of all lines: the largest number of decimals at which a number equals the value, how many numbers match at that many decimals, and the first three line numbers (counted from 1). (None, 0, []) when nothing matches. Pure function."""
    best, count, where = None, 0, []
    for line_number, line in enumerate(lines, start=1):
        for number, decimals in printed_numbers(line):
            compared = equal_after_rounding(value, value_decimals, number, decimals)
            if compared is None:
                continue
            if best is None or compared > best:
                best, count, where = compared, 1, [line_number]
            elif compared == best:
                count += 1
                if len(where) < 3 and line_number not in where:
                    where.append(line_number)
    return best, count, where


def read_lines(path):
    """Lines of a text file under the size cap."""
    with open(path, "rb") as handle:
        data = handle.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise ValueError(f"{path} is larger than {MAX_FILE_BYTES} bytes")
    return data.decode("utf-8", errors="replace").split("\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--values", required=True)
    parser.add_argument("--value-column", default="value")
    parser.add_argument("--label-columns", default="problem,quantity")
    parser.add_argument("--text", action="append", required=True, help="NAME=PATH, repeatable")
    parser.add_argument("--only-unmatched", action="store_true", help="print only the rows without a match at the full decimals of the value in the first text")
    args = parser.parse_args(argv)
    texts = []
    for item in args.text:
        if "=" not in item:
            print(f"refused\ta text is NAME=PATH; got {item!r}")
            return 2
        name, path = item.split("=", 1)
        texts.append((name, read_lines(path)))
    labels = [column for column in args.label_columns.split(",") if column]
    rows = list(csv.DictReader(read_lines(args.values), delimiter="\t", quoting=csv.QUOTE_NONE))
    header = labels + [args.value_column]
    for name, _ in texts:
        header += [f"{name}_decimals_compared", f"{name}_matches", f"{name}_first_lines"]
    print("\t".join(header))
    counts = {"rows": 0, "not_a_number": 0}
    for name, _ in texts:
        counts[f"{name}_full"] = counts[f"{name}_weaker"] = counts[f"{name}_none"] = 0
    for row in rows:
        if row.get(args.value_column) is None:
            continue
        counts["rows"] += 1
        parsed = parse_value(row[args.value_column])
        out = [row.get(column, "") for column in labels] + [row[args.value_column]]
        first_text_full = False
        if parsed is None:
            counts["not_a_number"] += 1
            out += ["not_a_number", "", ""] * len(texts)
        else:
            value, value_decimals = parsed
            for index, (name, lines) in enumerate(texts):
                best, count, where = best_match(value, value_decimals, lines)
                if best is None:
                    counts[f"{name}_none"] += 1
                    out += ["none", "0", ""]
                else:
                    full = best == value_decimals
                    counts[f"{name}_full" if full else f"{name}_weaker"] += 1
                    first_text_full = first_text_full or (index == 0 and full)
                    out += [f"{best} full" if full else str(best), str(count), ",".join(str(number) for number in where)]
        if not (args.only_unmatched and (first_text_full or parsed is None)):
            print("\t".join(out))
    print("summary\t" + "\t".join(f"{key} {value}" for key, value in counts.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
