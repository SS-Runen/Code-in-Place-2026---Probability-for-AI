#!/usr/bin/env python3
"""Counts for the note on the student's answers of 12:47 on 2026-12-01 (one-off; written by Claude Opus 5.5 on 2026-12-01; decision record, entries 474 to 476). Reads only; writes nothing.

Prints: the review table of 12:58 by rule in the list, outcome and reason; the list, the list of companies and the master split now; the item values of H03, C17 and C18 by method; the values converted and set aside;
the company table's new columns (rows with a value, with a flag), its first day, and its rows in another currency that need a rate of a month before 1999-01; the table from report text (rows, and rows with total assets, equity and the calculated total liabilities);
whether the candidate rows kept from the reading of report text hold a row of total liabilities; the covered companies of the report text, without total liabilities, and with a row in the queue of the run; the bytes of the queue file of the run against the queue of the keyed draw of 2026-11-30.
Run from the variant folder:  python -I -B "<this file>"      Output: labels and data only.
Changed 2026-12-01 at 13:39: the run of 13:38 stopped at a fault of this script (a path joined to a text by a plus sign); counts of the calculated liabilities by method were added.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PROCESSED = PROJECT / "Processed data"
MAX_ROWS = 5_000_000
SET_ASIDE_NAME = "values in another unit than the row's currency.tsv"


def table(path: Path, delimiter: str = "\t"):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter=delimiter)):
            if number >= MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    review = sorted((PROCESSED / "Companies left out").glob("review of the list under the rules of 2026-12-01 12.47, run of *.tsv"))[0]
    rows = list(table(review))
    print(f"review | {review.name} | companies {len(rows)} | put back {sum(1 for row in rows if row['outcome'] == 'put back')} | stay out {sum(1 for row in rows if row['outcome'] == 'stays out')}")
    for (rule, outcome), count in sorted(Counter((row["rule_in_the_list"], row["outcome"]) for row in rows).items()):
        print(f"review | rule in the list {rule} | {outcome} | {count}")
    for reason, count in Counter(row["reason"].split(";")[0] for row in rows).most_common():
        print(f"review | reason | {reason} | {count}")
    print(f"review | companies put back with a value that stays set aside | {sum(1 for row in rows if row['outcome'] == 'put back' and int(row['values_set_aside_by_stage_6'] or 0) > 0)}")
    listed = list(table(PROJECT / "Companies left out of the collection.tsv"))
    print(f"list | rows {len(listed)} | {'; '.join(row['company_number'] + ' ' + row['rule'][:2] for row in listed)}")
    print(f"list of companies | rows {sum(1 for _row in table(PROCESSED / 'Company list' / 'companies.tsv'))}")
    units = list(table(PROJECT / "Data splits" / "master" / "units.csv", ","))
    print(f"master split | units in force {len(units)} | on the test side {sum(1 for row in units if row['side'] == 'test')} | units put back {sum(1 for _row in table(PROJECT / 'Data splits' / 'master' / 'units put back.csv', ','))}")
    methods, converted, items, by_method, inputs_elsewhere = Counter(), 0, Counter(), Counter(), 0
    for row in table(PROCESSED / "Company item values" / "item values by company and fiscal year.tsv.gz"):
        if row["item"] in ("H03", "C17", "C18"):
            methods[(row["item"], "calculated" if row["method"].startswith("calculated") else "read")] += 1
            items[row["item"]] += 1
            if row["method"].startswith("calculated"):
                by_method[(row["item"], row["method"])] += 1
                inputs_elsewhere += "an input was read from another filing" in row["note"]
        converted += row["note"].startswith("converted into the currency of the row")
    for item in ("H03", "C17", "C18"):
        print(f"item values | {item} | values {items[item]} | read {methods[(item, 'read')]} | calculated {methods[(item, 'calculated')]}")
    print(f"item values | values converted into the currency of their row {converted} | values set aside {sum(1 for _row in table(PROCESSED / 'Company item values' / SET_ASIDE_NAME))}")
    for (item, method), count in sorted(by_method.items()):
        print(f"item values | {item} | calculated by the method | {method} | {count}")
    print(f"item values | calculated values whose note says that an input was read from another filing | {inputs_elsewhere}")
    company_rows, filled, flags = 0, Counter(), Counter()
    first_day, early_rows, early_currencies, early_ends = "9999", 0, Counter(), []
    for row in table(PROCESSED / "Tables of measures" / "company measures by fiscal year.tsv"):
        company_rows += 1
        first_day = min(first_day, row["period_start"] or row["fiscal_year_end"])
        if row["currency"] not in ("", "USD") and ((row["period_start"] or row["fiscal_year_end"]) < "1999-01-01" or row["fiscal_year_end"] < "1999-01-16"):
            early_rows += 1
            early_currencies[row["currency"]] += 1
            early_ends.append(row["fiscal_year_end"])
        for column in ("H03_total_liabilities", "C17_current_liabilities", "C18_noncurrent_liabilities", "C01_net_income_usd", "C02_total_assets_usd", "H03_total_liabilities_usd"):
            filled[column] += row[column] != ""
        for column in ("values_calculated", "values_not_convertible", "levels_without_a_dollar_value"):
            flags[column] += row[column] != ""
        flags["rows in another currency than the U.S. dollar"] += row["currency"] not in ("", "USD")
    print(f"company table | rows {company_rows} | the first day of a period (or a fiscal year end where no period is known) {first_day}")
    print(f"company table | rows in another currency than the U.S. dollar that need a rate of a month before 1999-01 {early_rows} | by currency {dict(early_currencies)} | fiscal year ends from {min(early_ends) if early_ends else ''} to {max(early_ends) if early_ends else ''}")
    for column, count in filled.items():
        print(f"company table | rows with a value | {column} | {count}")
    for column, count in flags.items():
        print(f"company table | rows with a flag | {column} | {count}")
    text_rows = list(table(PROCESSED / "Tables of measures" / "company measures from report text.tsv"))
    print(f"table from report text | rows {len(text_rows)} | companies {len({row['company_number'] for row in text_rows})}")
    for column in ("C02_total_assets", "C03_equity", "H03_total_liabilities_calculated_as_total_assets_less_equity"):
        print(f"table from report text | rows with a value | {column} | {sum(1 for row in text_rows if row[column] != '')} | companies {len({row['company_number'] for row in text_rows if row[column] != ''})}")
    pattern = re.compile(r"total\s+liabilities(?!\s+(and|&))", re.I)
    candidates = list(table(PROCESSED / "Values from report text" / "candidate rows.tsv"))
    print(f"report text on disk | candidate rows {len(candidates)} | of them rows whose text says total liabilities, not followed by 'and' or '&' {sum(1 for row in candidates if pattern.search(row['row']))}")
    queue = PROCESSED / "Price collection" / "price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv"
    drawn = PROCESSED / "Price collection" / "price queue of the keyed draw.tsv"
    print(f"queue of the run | rows {sum(1 for _row in table(queue))} | SHA-256 begins {sha(queue)[:16]} | the same bytes as the queue of the keyed draw of 2026-11-30 13.40 {sha(queue) == sha(drawn)}")
    text_path = {row["company_number"] for row in table(PROCESSED / "Collection coverage" / "companies.tsv") if row["covered"] == "yes" and row["data_path"] == "report text"}
    ranks = {}
    for row in table(queue):
        if row["company_number"] in text_path:
            ranks[row["company_number"]] = min(ranks.get(row["company_number"], 10 ** 9), int(row["rank"]))
    without_h03 = text_path - {row["company_number"] for row in text_rows if row["H03_total_liabilities_calculated_as_total_assets_less_equity"] != ""}
    print(f"report text | covered companies whose data path is the report text {len(text_path)} | of them without total liabilities in the table from report text {len(without_h03)} | with a row in the queue of the run {len(ranks)} | of those without total liabilities {len(set(ranks) & without_h03)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
