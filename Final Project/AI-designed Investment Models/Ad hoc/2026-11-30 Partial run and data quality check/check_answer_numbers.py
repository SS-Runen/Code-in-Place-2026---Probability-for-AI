#!/usr/bin/env python3
"""Builds the rows of the tables of `answer on whether code changes are necessary (written by the AI, 2026-11-30).md` from the saved outputs of `causes_upstream.py` and `weights_with_corrected_pairs.py`,
and requires that the answer holds every row word for word.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (decision record, entries 457 and 458). It reads the saved outputs and the answer and changes nothing. It shows that the answer says what the two programs printed, not that they are right.

Run from the variant folder:
  python -I -B "Ad hoc/2026-11-30 Partial run and data quality check/check_answer_numbers.py" [--print-rows] [--plant-error-in-rows]
--plant-error-in-rows raises the first digit of every row by one before the comparison: every row must then be reported as missing.
Bounds: two outputs of some dozens of lines. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANSWER = HERE / "answer on whether code changes are necessary (written by the AI, 2026-11-30).md"


def output(beginning: str) -> str:
    found = sorted(path for path in HERE.iterdir() if path.name.startswith(beginning) and path.suffix == ".txt")
    if len(found) != 1:
        raise SystemExit(f"expected one output whose name begins with {beginning!r}, found {len(found)}")
    return found[0].read_text(encoding="utf-8")


def grab(text: str, pattern: str) -> tuple[str, ...]:
    match = re.search(pattern, text, flags=re.M)
    if match is None:
        raise SystemExit(f"the pattern {pattern!r} was not found in an output")
    return match.groups()


def n(value: str | int) -> str:
    return f"{int(value):,}"


def rows() -> list[str]:
    causes = output("causes upstream, third run")
    weights = output("weights with corrected pairs")
    out = []
    opening, period, total, held = grab(causes, r"^U5 .* opening equity as printed (-?\d+) \| profit or loss of the period as printed (-?\d+) \| their sum (-?\d+) \|.*the table holds (-?\d+)")
    out.append(f"| 1 | Stage 9, an agent's answer | The equity of company 794929 for 2018 is {n(held)} in the table. The report's own lines give {n(opening)} and {n(period)}, which add to {n(total)}; the report prints the sum as \"(75,3598)\". |")
    odd, = grab(causes, r"^U2 \| stage 6 \| values of money items whose unit is no currency[^|]*\| (\d+) \|")
    out.append(f"| 2 | Stage 6, `unit_fits` | {n(odd)} values of the item C08 (purchase obligations) carry a unit that is no currency (aircraft, item, Decimal). They are counts, and they stand in a column of amounts. |")
    mixed, mixed_companies = grab(causes, r"^U3 \| stage 14 \| rows of the company table whose notes say '[^']+' (\d+) \| companies (\d+)")
    by_rule, = grab(causes, r"^U3 \| one currency has a fact for every money item of the row[^|]*\| rows (\d+)")
    tagged, = grab(causes, r"^U3 \| no currency has a fact for every money item of the row[^|]*\| rows (\d+)")
    not_a_mix, = grab(causes, r"^U3 \| the row's items are in one currency[^|]*\| rows (\d+)")
    usd, = grab(causes, r"^U3 \| the currency that has a fact for every money item[^|]*\| \{'USD': (\d+)")
    same_day, = grab(causes, r"^U3 \| rows in which an item has facts in two currencies filed on the same day[^|]*\| (\d+)")
    out.append(f"| 3 | Stages 4 and 6, the rule of choice | {n(mixed)} rows of {n(mixed_companies)} companies have items in more than one currency. In {n(by_rule)} of them one currency has a fact for every money item (the U.S. dollar in {n(usd)}); in {n(tagged)} none has; "
               f"{n(not_a_mix)} carry only a unit that is no currency. In {n(same_day)} rows an item has facts in two currencies filed on the same day. |")
    fill = sum(int(count) for count in re.findall(r"^U4 \|[^|]*\|[^|]*\| a currency has both inputs \| (\d+)", causes, flags=re.M))
    no_fill = sum(int(count) for count in re.findall(r"^U4 \|[^|]*\|[^|]*\| no currency has both inputs \| (\d+)", causes, flags=re.M))
    out.append(f"| 3 | Stage 14, the four ratios | Of the {n(fill + no_fill)} ratio cells that are empty because their two inputs are in different currencies, {n(fill)} would be filled if one currency were taken for both inputs; {n(no_fill)} would not. |")
    several, pairs, two, two_companies = grab(causes, r"^U1 \| stage 4 \| covered companies with a profit by fiscal year \d+ \| with profits in more than one currency over their years (\d+) \| pairs of consecutive years 2010 to 2025 (\d+) \| pairs whose two profits are in different currencies (\d+) \| companies with such a pair (\d+)")
    assets_several, = grab(causes, r"^U2 \| stage 6 \| item C02 \| companies with a value \d+ \| with values in more than one currency over their years (\d+)")
    out.append(f"| 3 | Stages 4 and 6, from year to year | {n(several)} companies have their profit in more than one currency over their years, and {n(assets_several)} their total assets. {n(two)} of {n(pairs)} pairs of consecutive years hold two profits in different currencies ({n(two_companies)} companies). |")
    both, different, above, above_different = grab(causes, r"^U9 \| stage 6 \| rows with total assets and equity (\d+) \| of them taken from filings of different days (\d+) \| rows with equity above total assets (\d+) \| of them taken from filings of different days (\d+)")
    p_both, p_different, p_above, p_above_different = grab(causes, r"^U9 \| stage 6 \| rows with total assets and physical assets (\d+) \| of them taken from filings of different days (\d+) \| rows with physical assets above total assets (\d+) \| of them taken from filings of different days (\d+)")
    out.append(f"| 4 | Stage 6, the rule of choice | Total assets and equity come from filings of different days in {n(different)} of {n(both)} rows. Of the {n(above)} rows in which equity is above total assets, {n(above_different)} are such rows. "
               f"For physical assets: {n(p_different)} of {n(p_both)} rows, and {n(p_above_different)} of the {n(p_above)} rows in which physical assets are above total assets. |")
    two_ends, = grab(causes, r"^U8 \| stage 4 \| covered companies with two fiscal year ends in one calendar year (\d+)")
    replaced, not_a_year, all_pairs, not_a_year_companies = grab(causes, r"^U8 \| use in the price tool \| fiscal years 2010 to 2025 whose profit is replaced[^|]*? (\d+) \| pairs of calendar years whose two fiscal year ends are not 350 to 380 days apart (\d+) of (\d+) \| companies with such a pair (\d+)")
    out.append(f"| 5 | `profit_outcomes` in `General tools/price_collection.py` | {n(two_ends)} companies have two fiscal year ends in one calendar year. The function files a profit under that calendar year, so {n(replaced)} fiscal years are replaced by a later one, "
               f"and {n(not_a_year)} of {n(all_pairs)} pairs ({n(not_a_year_companies)} companies) are not two fiscal years that follow each other. |")
    with_pair, pairs_two, changed = grab(causes, r"^U1 \| use in the price tool \(training side only\) \| companies with the outcome[^|]*? (\d+) \| pairs in two currencies among their pairs (\d+) \| companies whose outcome changes[^|]*? (\d+)")
    out.append(f"| 5 | The same function | It compares two profits without a look at their currency: {n(pairs_two)} pairs in {n(with_pair)} companies of the training side. The outcome of {n(changed)} of them changes, or falls below three pairs, when such pairs are left out. |")
    o1 = grab(weights, r"^outcome \| O1[^|]*\| training companies with it as the tool computes it (\d+) \| with the pairs corrected \d+ \| in both (\d+) \| of those, with another value (\d+)")
    o2 = grab(weights, r"^outcome \| O2[^|]*\| training companies with it as the tool computes it (\d+) \| with the pairs corrected \d+ \| in both (\d+) \| of those, with another value (\d+)")
    out.append(f"| 5 | Effect on single companies, training side | With both faults corrected, the share of years with a profit above zero differs for {n(o1[2])} of {n(o1[1])} companies, and the share of year pairs in which profit rose for {n(o2[2])} of {n(o2[1])}. |")
    moved = re.findall(r"^weight \| (\w+) \| as the tool computes it ([\d.]+) \| with the pairs corrected ([\d.]+)", weights, flags=re.M)
    rho = grab(weights, r"^rho \| as the tool computes it ([\d.]+) \| with the pairs corrected ([\d.]+)")
    out.append("| 5 | Effect on the weights that ordered the fetch until 12:39 | " + "; ".join(f"{name.replace('_', ' ')} {first} to {second}" for name, first, second in moved) + f"; rho {rho[0]} to {rho[1]}. |")
    built, negative, both_negative = grab(causes, r"^U12 .* rows with return on equity built (\d+) \| of them built on equity below zero (\d+) \| of those, with a profit below zero as well, so that the ratio is above zero (\d+)")
    out.append(f"| 6 | Stage 14, return on equity | The ratio is built for {n(built)} rows; {n(negative)} of them have equity below zero, and in {n(both_negative)} of those the profit is below zero as well, so that the ratio is above zero. |")
    zero, below = grab(causes, r"^U9 \| stage 6 \| rows with total assets exactly zero (\d+) \| below zero (\d+)")
    roa_negative, share_negative = grab(causes, r"^U12 \| stage 14 \| rows with return on assets built on total assets below zero (\d+) \| rows with equity against total assets built on total assets below zero (\d+)")
    out.append(f"| 6 | Stage 14, total assets | Total assets are exactly zero in {n(zero)} rows and below zero in {n(below)}. Return on assets is built on total assets below zero in {n(roa_negative)} rows, equity against total assets in {n(share_negative)}. |")
    found = sum(int(count) for count in re.findall(r"^U6 \|[^|]*\|[^|]*\| facts with that difference or product stand in the SEC's file \| (\d+)", causes, flags=re.M))
    missing = sum(int(count) for count in re.findall(r"^U6 \|[^|]*\|[^|]*\| NOT FOUND \| (\d+)", causes, flags=re.M))
    out.append(f"| Stage 4, profit figures calculated from several facts | {n(found + missing)} figures of covered companies; facts with the stated difference or product stand in the SEC's file for {n(found)}; not found: {n(missing)}. |")
    twice = [int(count) for count in re.findall(r"standing twice(?: in the profit table)? (\d+)", causes)]
    out.append(f"| Keys of the profit, item, company, economy and price tables | A key that stands twice: {n(sum(twice))} in {n(len(twice))} tables. |")
    months, companies = grab(causes, r"pairs of company and month that stand under two symbols (\d+) in (\d+) companies")
    out.append(f"| Price table, two symbols of one company | {n(months)} pairs of company and month stand under two symbols, in {n(companies)} companies. |")
    list_rows, without = grab(causes, r"^U10 \| stage 13 \| the provider's list of symbols: rows (\d+), rows without a first or a last date (\d+)")
    out.append(f"| Stage 13, answers without prices | The provider's list has {n(list_rows)} rows and {n(without)} without dates; FNGR and LFC both stand there with dates, so a rule that reads the list could not have left them out. |")
    files, sent, share = grab(causes, r"^U11 \| stage 13 \| files that the first price provider sent in November 2026, by the download manifest (\d+) \| their bytes (\d+) \| share of the monthly limit of 1 GB ([\d.]+)")
    out.append(f"| Stage 13, the monthly limit of 1 GB | {n(files)} files with {n(sent)} bytes in November: {float(share) * 100:.1f} percent of the limit. |")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--print-rows", action="store_true")
    parser.add_argument("--plant-error-in-rows", action="store_true")
    arguments = parser.parse_args(argv)
    built = rows()
    if arguments.print_rows:
        print("\n".join(built))
        return 0
    if arguments.plant_error_in_rows:
        built = [re.sub(r"(?<=[ (])(\d)(?=[\d,.]* )", lambda match: str((int(match.group(1)) + 1) % 10), row, count=1) if not re.match(r"^\| \d \|", row) else row[:6] + re.sub(r"(\d)", lambda match: str((int(match.group(1)) + 1) % 10), row[6:], count=1) for row in built]
    answer = ANSWER.read_text(encoding="utf-8")
    missing = [row for row in built if row not in answer]
    for row in missing:
        print(f"MISSING | {row[:150]}")
    print(f"rows built from the outputs {len(built)} | rows that the answer does not hold word for word {len(missing)}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
