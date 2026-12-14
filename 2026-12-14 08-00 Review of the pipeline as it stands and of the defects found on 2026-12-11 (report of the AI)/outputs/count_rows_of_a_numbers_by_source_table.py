"""Counts the rows of tables written by `numbers_by_source.py` by the columns `strength` and `in_inventory`, and compares two such tables row by row.

Written by a helper agent (`data-analyst`, Claude Fable 5.2) on 2026-12-14 from brief 5 (part D) of the review folder this file stands in. It reads only; it prints labels and counts.

Use
  python -I -B count_rows_of_a_numbers_by_source_table.py --table NAME=PATH [--table NAME=PATH ...] [--compare FIRST_NAME,SECOND_NAME]

Per table it prints (the set every count is taken in is the table named in the first cell of the line):
  rows                                          data rows (the header line is not counted)
  rows_by_strength                              one line per value of `strength`
  strong_rows_by_in_inventory                   among the rows with `strength` = `strong`: one line per value of `in_inventory` (an empty value is printed as `(empty)`)
  strong_rows_not_in_inventory_by_form_of_token among the rows with `strength` = `strong` and `in_inventory` = `no`: how many tokens are made of exactly four digits, and how many of those lie from 1900 to 2099 (this program's definition of "a four-digit year"); before these two counts it prints every distinct token of that set with the number of its rows, so that the definition can be judged against the tokens themselves
With --compare it prints, for the two named tables: whether the files are identical byte for byte; the rows of each; how many keys (line, token, counted with their multiplicity) stand in both, only in the first, only in the second; and, among the keys that stand in both, in how many the whole rows are equal (rows with the same key are paired in file order).

Bounds on memory: a table above 20,000,000 bytes is refused.

The functions that compute are pure. Reading files and printing happen in `read_table` and `main`.
"""

import argparse
import collections
import csv
import hashlib
import os
import re
import sys

MAX_TABLE_BYTES = 20_000_000
NEEDED_COLUMNS = ("line", "token", "strength", "in_inventory")


def counts_of_table(header, rows):
    """The counts that the module docstring lists, as a dictionary. Pure function."""
    column = {name: header.index(name) for name in NEEDED_COLUMNS}
    by_strength = collections.Counter(row[column["strength"]] for row in rows)
    strong = [row for row in rows if row[column["strength"]] == "strong"]
    strong_by_inventory = collections.Counter(row[column["in_inventory"]] for row in strong)
    strong_not_in_inventory = [row for row in strong if row[column["in_inventory"]] == "no"]
    tokens = collections.Counter(row[column["token"]] for row in strong_not_in_inventory)
    four_digits = [row[column["token"]] for row in strong_not_in_inventory if re.fullmatch(r"[0-9]{4}", row[column["token"]])]
    years = [token for token in four_digits if 1900 <= int(token) <= 2099]
    return {"rows": len(rows), "by_strength": by_strength, "strong_by_inventory": strong_by_inventory, "strong_not_in_inventory": len(strong_not_in_inventory), "tokens": tokens, "four_digit_tokens": len(four_digits), "four_digit_years": len(years)}


def comparison_of_tables(header_first, rows_first, header_second, rows_second):
    """Counts of keys (line, token) with multiplicity in both tables, only in the first, only in the second, and of paired rows that are equal in every cell. Pure function."""
    def by_key(header, rows):
        line, token = header.index("line"), header.index("token")
        grouped = collections.defaultdict(list)
        for row in rows:
            grouped[(row[line], row[token])].append(row)
        return grouped
    first, second = by_key(header_first, rows_first), by_key(header_second, rows_second)
    in_both = only_first = only_second = equal_rows = 0
    for key in set(first) | set(second):
        a, b = first.get(key, []), second.get(key, [])
        shared = min(len(a), len(b))
        in_both += shared
        only_first += len(a) - shared
        only_second += len(b) - shared
        equal_rows += sum(1 for position in range(shared) if a[position] == b[position])
    return {"headers_equal": header_first == header_second, "in_both": in_both, "only_first": only_first, "only_second": only_second, "equal_rows_among_those_in_both": equal_rows}


def read_table(path):
    """Header and rows of a tab-separated table without quoting; also the SHA-256 of the file. Refuses a file above MAX_TABLE_BYTES or without the needed columns."""
    if os.path.getsize(path) > MAX_TABLE_BYTES:
        raise ValueError("table above %d bytes: %s" % (MAX_TABLE_BYTES, path))
    with open(path, "rb") as handle:
        content = handle.read()
    digest = hashlib.sha256(content).hexdigest()
    lines = content.decode("utf-8").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    table = list(csv.reader(lines, delimiter="\t", quoting=csv.QUOTE_NONE))
    header, rows = table[0], table[1:]
    missing = [name for name in NEEDED_COLUMNS if name not in header]
    if missing:
        raise ValueError("%s lacks the column(s) %s" % (path, ", ".join(missing)))
    return header, rows, digest, len(content)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Counts the rows of tables written by numbers_by_source.py by strength and in_inventory.")
    parser.add_argument("--table", action="append", required=True, metavar="NAME=PATH")
    parser.add_argument("--compare", default=None, metavar="FIRST_NAME,SECOND_NAME")
    arguments = parser.parse_args(argv)
    tables = {}
    for item in arguments.table:
        name, separator, path = item.partition("=")
        if not separator or not name or name in tables:
            print("refused\ta table is NAME=PATH with a name that is not given twice; got %r" % item)
            return 2
        tables[name] = read_table(path)
    for name, (header, rows, digest, size) in tables.items():
        counts = counts_of_table(header, rows)
        print("%s\tbytes\t%d\tsha256\t%s" % (name, size, digest))
        print("%s\trows\t%d" % (name, counts["rows"]))
        for value, number in sorted(counts["by_strength"].items()):
            print("%s\trows_by_strength\t%s\t%d" % (name, value, number))
        for value, number in sorted(counts["strong_by_inventory"].items()):
            print("%s\tstrong_rows_by_in_inventory\t%s\t%d" % (name, value if value else "(empty)", number))
        print("%s\tstrong_rows_not_in_inventory\t%d" % (name, counts["strong_not_in_inventory"]))
        for token, number in sorted(counts["tokens"].items()):
            print("%s\ttoken_among_the_strong_rows_not_in_inventory\t%s\trows\t%d" % (name, token, number))
        print("%s\tstrong_rows_not_in_inventory_whose_token_is_exactly_four_digits\t%d" % (name, counts["four_digit_tokens"]))
        print("%s\tstrong_rows_not_in_inventory_whose_token_is_four_digits_from_1900_to_2099\t%d" % (name, counts["four_digit_years"]))
    if arguments.compare:
        first_name, _, second_name = arguments.compare.partition(",")
        if first_name not in tables or second_name not in tables:
            print("refused\t--compare names a table that was not given")
            return 2
        first, second = tables[first_name], tables[second_name]
        result = comparison_of_tables(first[0], first[1], second[0], second[1])
        print("compare\t%s\t%s\tidentical_byte_for_byte\t%s" % (first_name, second_name, "yes" if first[2] == second[2] and first[3] == second[3] else "no"))
        print("compare\t%s\t%s\theaders_equal\t%s" % (first_name, second_name, "yes" if result["headers_equal"] else "no"))
        print("compare\t%s\t%s\tkeys_line_and_token_in_both\t%d" % (first_name, second_name, result["in_both"]))
        print("compare\t%s\t%s\tkeys_only_in_%s\t%d" % (first_name, second_name, first_name, result["only_first"]))
        print("compare\t%s\t%s\tkeys_only_in_%s\t%d" % (first_name, second_name, second_name, result["only_second"]))
        print("compare\t%s\t%s\trows_equal_in_every_cell_among_the_keys_in_both\t%d" % (first_name, second_name, result["equal_rows_among_those_in_both"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
