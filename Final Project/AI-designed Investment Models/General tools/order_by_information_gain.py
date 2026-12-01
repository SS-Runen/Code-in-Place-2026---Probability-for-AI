#!/usr/bin/env python3
"""The order of a targeted collection: companies whose data are to be completed by a few more requests, ordered by the estimated contribution of each to information gain.

Written by the AI (Claude Opus 5.5) on 2026-12-01 at the student's answers of 12:47 ("follow the new prioritization scheme that orders companies in the pipeline based on their estimated or approximated contribution to information
gain after their data is collected and processed to be part of the training or test data subsets") and of the afternoon ("Yes, add them to the queue as well. If they do not need information from the limited pricing API calls, don't
waste API calls on them. The data pipeline functions should be modularized and flexible enough to accommodate such targeted data collection or augmentation"; decision record, entries 474 and 477).
It changes no file of the pipeline and sends no request. The price fetch keeps the order of its queue file; this tool only reads that file.

Input: a table (tab-separated) with a column company_number, a column values_missing (how many of the values that the collection is to fill the company lacks, given by the caller), and any other columns, which are carried along unchanged.
Output: the same rows in the order of the collection, with the columns of ADDED.
The order, key by key (the AI's choices, stated so that they can be judged):
  1. price_state: when the company's data can count in a model with a price outcome, the outcome of the research (cells 37 to 42 of the student's notebook): "prices on disk" first, then "in the stretch of the next price run",
     then "later in the price queue", then "no row in the price queue" (no symbol that a provider serves for its dates, or no price of its own at the providers). The stretch is the start of the queue file whose symbols to fetch
     fit into the symbols that the next run can fetch (argument --symbols; `General tools/price_draw.py capacity` plays the run through).
  2. values_missing, more first: one request then fills more values.
  3. information_bits, larger first: what the company adds in estimate 5 of `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md` (section 7): log2(1 + h) / 2 bits,
     with h = x' M^-1 x its leverage at the set of companies that have prices when the next price run has ended (those on disk and those of the stretch), x, M and the levels as `General tools/price_draw.py` defines them.
     A level that no company of that set and no served company holds adds 1 / RIDGE to h: M is block-diagonal there, so this is exact. A company that is not covered gets no bits and stands last within its state.
  4. keyed_fraction, smaller first, for ties: from SHA-256 of "<seed text of the master split>|<name of the order>|<company number>".
Estimate 5 uses no outcome, only the levels of features and business measures; it does not see the values that the collection fills. Key 2 stands for those.

Command
  order --input FILE --output FILE --name TEXT [--queue FILE] [--symbols N]: writes the ordered table (never replaces a file) and prints how many rows each key sorts into each group.
Bounds: the preparation of `price_draw.py` (one stream over the company table, about 50 MB; matrices of about a hundred rows); at most MAX_ROWS input rows.
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import math
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
QUEUE = PROJECT / "Processed data" / "Price collection" / "price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv"
STATES = ("prices on disk", "in the stretch of the next price run", "later in the price queue", "no row in the price queue")
ADDED = ["order", "price_state", "rank_in_the_price_queue", "information_bits", "keyed_fraction"]
MAX_ROWS = 100_000


def price_state_of(company: str, with_prices: set[str], stretch: set[str], queue: set[str]) -> str:
    """The price state of a company (key 1). Pure."""
    if company in with_prices:
        return STATES[0]
    if company in stretch:
        return STATES[1]
    if company in queue:
        return STATES[2]
    return STATES[3]


def leverage_with_unknown_levels(levels: list[tuple[str, str]], place: dict[tuple[str, str], int], inverse: list[list[float]], ridge: float) -> float:
    """h = x' M^-1 x for a company's levels; a level without a position (held by no company of M) adds 1 / ridge. Pure."""
    known = [0] + [place[level] for level in levels if level in place]
    unknown = sum(1 for level in levels if level not in place)
    return sum(inverse[a][b] for a in known for b in known) + unknown / ridge


def bits_of(leverage: float) -> float:
    """What a company adds to the information, in bits: log2(1 + h) / 2. Pure."""
    return math.log2(1.0 + leverage) / 2.0


def keyed_fraction(seed_text: str, name: str, company: str) -> float:
    """A number in [0, 1) that depends only on the seed text, the name of the order and the company number. Pure."""
    return int(hashlib.sha256(f"{seed_text}|{name}|{company}".encode("utf-8")).hexdigest()[:13], 16) / 16 ** 13


def ordered(rows: list[dict]) -> list[dict]:
    """Rows with price_state, values_missing, information_bits ('' for none) and keyed_fraction, in the order of the four keys. Pure."""
    return sorted(rows, key=lambda row: (STATES.index(row["price_state"]), -int(row["values_missing"]), -(float(row["information_bits"]) if row["information_bits"] != "" else -1.0), float(row["keyed_fraction"])))


def loaded(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def command_order(arguments: argparse.Namespace) -> int:
    output = Path(arguments.output)
    if output.exists():
        print(f"refused | the output exists and is never replaced | {output.name}")
        return 2
    with open(arguments.input, encoding="utf-8", newline="") as handle:
        rows = []
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise SystemExit("refused | the input has more rows than MAX_ROWS")
            rows.append(row)
    draw = loaded("price_draw_for_the_order", PROJECT / "General tools" / "price_draw.py")
    tool = draw.price_tool()
    seed_text = draw.seed_text_of_the_master_split()
    data = draw.prepared(tool)
    with open(arguments.queue, encoding="utf-8", newline="") as handle:
        queue_rows = list(csv.DictReader(handle, delimiter="\t"))
    rank = {row["company_number"]: row["rank"] for row in queue_rows}
    to_fetch = {unit["id"]: unit for unit in data["frame"] + data["without_a_year"]}
    taken, spent = draw.stretch([to_fetch[row["company_number"]] for row in queue_rows if row["company_number"] in to_fetch], arguments.symbols)
    with_prices, stretch = {unit["id"] for unit in data["given"]}, {unit["id"] for unit in taken}
    place, size = data["place"], data["size"]
    matrix = draw.ridge_matrix(size)
    draw.add_rows(matrix, [data["rows"][number] for number in sorted(with_prices | stretch)], [1.0] * len(with_prices | stretch))
    inverse, _log_determinant = draw.invert(matrix)
    covered = {company["id"]: company for company in tool.covered_companies()}
    print(f"set of the estimate | companies with prices on disk {len(with_prices)} | stretch of the next run {len(stretch)} (symbols {spent} of {arguments.symbols}) | positions {size}")
    for row in rows:
        company = row["company_number"]
        levels = data["levels"].get(company)
        if levels is None and company in covered:
            levels = draw.levels_of({**covered[company], "id": company}, tool.FEATURES, data["medians"], data["cuts"])
        row["price_state"] = price_state_of(company, with_prices, stretch, set(rank))
        row["rank_in_the_price_queue"] = rank.get(company, "")
        row["information_bits"] = "" if levels is None else f"{bits_of(leverage_with_unknown_levels(levels, place, inverse, draw.RIDGE)):.6f}"
        row["keyed_fraction"] = f"{keyed_fraction(seed_text, arguments.name, company):.9f}"
    result = ordered(rows)
    for index, row in enumerate(result, start=1):
        row["order"] = index
    columns = ADDED + [column for column in rows[0] if column not in ADDED] if rows else ADDED
    with open(output, "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(result)
    states = Counter(row["price_state"] for row in result)
    missing = Counter((row["price_state"], row["values_missing"]) for row in result)
    print("price state | " + " | ".join(f"{state} {states.get(state, 0)}" for state in STATES))
    print("values missing within each state | " + " | ".join(f"{state}, {values}: {count}" for (state, values), count in sorted(missing.items(), key=lambda item: (STATES.index(item[0][0]), -int(item[0][1])))))
    bits = [float(row["information_bits"]) for row in result if row["information_bits"] != ""]
    print(f"information bits | companies with bits {len(bits)} | without {len(result) - len(bits)} | smallest {min(bits):.4f} | largest {max(bits):.4f}" if bits else "information bits | none")
    print(f"table | {output.name} | rows {len(result)}")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    order = commands.add_parser("order")
    order.add_argument("--input", required=True)
    order.add_argument("--output", required=True)
    order.add_argument("--name", required=True, help="the name of the order; it enters the keyed fraction")
    order.add_argument("--queue", default=str(QUEUE), help="the queue file of the price fetch")
    order.add_argument("--symbols", type=int, default=425, help="the symbols that the next price run can fetch (425 by the play-through of 2026-12-01 at 14:23)")
    arguments = parser.parse_args(argv)
    return {"order": command_order}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
