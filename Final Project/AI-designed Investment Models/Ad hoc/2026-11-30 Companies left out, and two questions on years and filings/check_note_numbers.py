#!/usr/bin/env python3
"""Builds the rows of the tables of `note (written by the AI, 2026-11-30).md` of this folder from the saved outputs of the programs, and requires that the note holds every row word for word.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (decision record, entries 459 and 460). It reads the saved outputs and the note and changes nothing. It shows that the note says what the programs printed, not that the programs are right.
The outputs of the pipeline's own programs (the search for companies to leave out, the coverage build, stage 6, the two commands of stage 14) are copies in this folder: their originals lie under `Processed data/`, which is not in git.

Run from the variant folder:
  python -I -B "Ad hoc/2026-11-30 Companies left out, and two questions on years and filings/check_note_numbers.py" [--print-rows] [--plant-error-in-rows]
--plant-error-in-rows raises the first digit of every row's text by one before the comparison: every row must then be reported as missing.
Bounds: the outputs are some dozens of lines each. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOTE = HERE / "note (written by the AI, 2026-11-30).md"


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
    find = output("copy of the output of the search for companies to leave out")
    coverage = output("copy of the output of the coverage build")
    stage6_before, stage6 = output("copy of the output of stage 6 before"), output("copy of the output of stage 6 after")
    companies_before, companies = output("copy of the output of stage 14 companies before"), output("copy of the output of stage 14 companies after")
    prices_before, prices = output("copy of the output of stage 14 prices before"), output("copy of the output of stage 14 prices after")
    queue = output("queue, run of")
    years = output("years, second run")
    filings = output("filings, run of")
    columns = output("column check on the tables after the removal")
    raw = output("raw-file check on the tables after the removal")
    out = []
    # table 1: who leaves
    r1, = grab(find, r"^found \| R1[^|]*\| companies (\d+)")
    r2, = grab(find, r"^found \| R2, a purchase obligation[^|]*\| companies (\d+)")
    added, = grab(find, r"^list \|[^|]*\| rows before \d+ \| rows to add (\d+)")
    out.append(f"| R1, the profit stands in more than one currency over the fiscal years | {n(r1)} companies |")
    out.append(f"| R2, a purchase obligation is tagged in a unit that is no currency | {n(r2)} companies |")
    out.append(f"| The list `Companies left out of the collection.tsv` | {n(added)} companies |")
    m1, = grab(find, r"^counted, no rule of removal \| M1[^|]*\| companies outside the list and outside R1 and R2: (\d+)")
    m2, = grab(find, r"^counted, no rule of removal \| M2[^|]*\| companies outside the list and outside R1 and R2: (\d+)")
    m3, = grab(find, r"^counted, no rule of removal \| M3[^|]*\| companies outside the list and outside R1 and R2: (\d+)")
    stay, = grab(find, r"^counted, no rule of removal \| companies under M1, M2 or M3 that stay in the list of targets \| (\d+)")
    out.append(f"| Counted and NOT removed: another item changes currency over the years | {n(m1)} companies |")
    out.append(f"| Counted and NOT removed: the values of one fiscal year are in more than one currency | {n(m2)} companies |")
    out.append(f"| Counted and NOT removed: another item in a unit that is no currency | {n(m3)} companies |")
    out.append(f"| Counted and NOT removed, in all (a company can be in two of the three counts) | {n(stay)} companies |")
    # table 2: what changed in the tables
    before, now, leaving, entering = grab(coverage, r"^covered set \| in the table on disk (\d+) \| by this build (\d+) \| leaving (\d+) \| entering (\d+)")
    out.append(f"| Covered companies (stage 3) | {n(before)} | {n(now)} | {n(leaving)} leave, {n(entering)} enter |")
    def six(text: str) -> tuple[str, str]:
        return grab(text, r"^count \| at least one item value \| (\d+)")[0], grab(text, r"^count \| rows written \| (\d+)")[0]

    (c_before, r_before), (c_now, r_now) = six(stage6_before), six(stage6)
    out.append(f"| Item values (stage 6): companies with a value; rows | {n(c_before)}; {n(r_before)} | {n(c_now)}; {n(r_now)} | {n(int(c_before) - int(c_now))} companies and {n(int(r_before) - int(r_now))} rows fewer |")
    fourteen = lambda text: grab(text, r"^companies \| covered \d+ \| in the table by fiscal year (\d+) \| rows (\d+) \|")
    (a, b), (c, d) = fourteen(companies_before), fourteen(companies)
    out.append(f"| Company measures by fiscal year (stage 14): companies; rows | {n(a)}; {n(b)} | {n(c)}; {n(d)} | {n(int(a) - int(c))} companies and {n(int(b) - int(d))} rows fewer |")
    price = lambda text: (grab(text, r"^prices \| rows \| (\d+)")[0], grab(text, r"^prices \| covered companies with a row in the price table \| (\d+)")[0], grab(text, r"^prices \| company and symbol pairs \| (\d+)")[0])
    (pr, pc, pp), (qr, qc, qp) = price(prices_before), price(prices)
    out.append(f"| Month-end prices (stage 14): companies with a row; pairs of company and symbol; months | {n(pc)}; {n(pp)}; {n(pr)} | {n(qc)}; {n(qp)}; {n(qr)} | {n(int(pc) - int(qc))} companies and {n(int(pr) - int(qr))} months fewer |")
    in_table, written, missing = grab(companies, r"^report text \| corrections in the table of corrections (\d+) \| values written with a corrected number (\d+) \| corrections that found no value to correct (\d+)")
    out.append(f"| Corrections of values from report text (stage 14) | none | {n(in_table)} in the table of corrections | {n(written)} value written with the corrected number; {n(missing)} corrections without a value to correct |")
    # table 3: the queue of the run
    rows_all, of_left, kept, inside = grab(queue, r"^queue \| rows (\d+) \| rows of companies left out (\d+) \| rows kept (\d+) \| of the rows that leave, inside the stretch planned (\d+)")
    out.append(f"| Rows of the queue of the keyed draw | {n(rows_all)}; {n(of_left)} are of companies left out ({n(inside)} of them inside the stretch that was planned); {n(kept)} are kept |")
    was = grab(queue, r"^queue \| the queue as it was \| symbols still to fetch (\d+) \| the first (\d+) symbols reach rank (\d+) \| companies among them (\d+) \| of the \d+ symbols, for companies left out (\d+)")
    new = grab(queue, r"^queue \| the queue without the companies left out \| symbols still to fetch (\d+) \| the first (\d+) symbols reach rank (\d+) \| companies among them (\d+) \| of the \d+ symbols, for companies left out (\d+)")
    out.append(f"| The first {n(was[1])} symbols still to fetch | before: they reach rank {n(was[2])}, {n(was[3])} companies, {n(was[4])} symbol for a company left out; now: rank {n(new[2])}, {n(new[3])} companies, {n(new[4])} symbols for a company left out |")
    out.append(f"| Symbols still to fetch in the whole queue | {n(was[0])} before, {n(new[0])} now |")
    # table 4: years
    get = lambda label: grab(years, rf"^years \| {re.escape(label)} \| (\d+)")[0]
    companies_y, fiscal_years = grab(years, r"^years \| covered companies with a profit by fiscal year (\d+) \| fiscal years (\d+)")
    out.append(f"| Covered companies with a profit by fiscal year; fiscal years in the profit table | {n(companies_y)}; {n(fiscal_years)} |")
    out.append(f"| (a) The calendar year of the fiscal year end, as now | {n(get('(a) calendar year of the fiscal year end: fiscal years that share their label with another fiscal year of the company'))} fiscal years share their year with another of the same company "
               f"({n(get('(a) calendar year of the fiscal year end: companies with a shared label'))} companies); {n(get('(a) calendar year of the fiscal year end: of them, pairs whose two fiscal years do not end 350 to 380 days apart'))} of "
               f"{n(get(chr(40) + 'a) calendar year of the fiscal year end: pairs ' + chr(39) + 'this label against the label before' + chr(39)))} pairs \"this year against the year before\" are not two fiscal years that follow each other |")
    out.append(f"| (b) The calendar year in which most days of the fiscal year lie | {n(get('(b) calendar year in which most days of the fiscal year lie: fiscal years that share their label with another fiscal year of the company'))} fiscal years share their year "
               f"({n(get('(b) calendar year in which most days of the fiscal year lie: companies with a shared label'))} companies); {n(get('(b) calendar year in which most days of the fiscal year lie: of them, pairs whose two fiscal years do not end 350 to 380 days apart'))} of "
               f"{n(get(chr(40) + 'b) calendar year in which most days of the fiscal year lie: pairs ' + chr(39) + 'this label against the label before' + chr(39)))} pairs are not two fiscal years that follow each other |")
    out.append(f"| (c) No calendar year: a fiscal year against the one that ends 350 to 380 days before it | {n(get('(c) pairs of fiscal years that end 350 to 380 days apart'))} pairs |")
    out.append(f"| Two fiscal year ends of one company that follow each other in the table | 1 to 10 days apart: {n(get('gap: 1 to 10 days (one fiscal year under two end dates)'))} ({n(get('companies with two fiscal year ends 1 to 10 days apart'))} companies); "
               f"11 to 349 days apart: {n(get('gap: 11 to 349 days (a shorter year or a changed fiscal year)'))} ({n(get('companies with two fiscal year ends 11 to 349 days apart'))} companies); 350 to 380 days: {n(get('gap: 350 to 380 days (a fiscal year after the one before)'))}; "
               f"381 to 760 days: {n(get('gap: 381 to 760 days (a fiscal year is missing in between)'))}; more than 760 days: {n(get('gap: more than 760 days'))} |")
    # table 5: filings
    for word, name in (("equity", "Equity"), ("physical assets", "Physical assets")):
        f = lambda label: grab(filings, rf"^filings \| {re.escape(word)}: {re.escape(label)} \| (\d+)")[0]
        out.append(f"| {name} and total assets: rows in one currency; rows where {word} is above total assets | {n(f(f'rows with total assets and {word} in one currency'))}; {n(f(f'rows with {word} above total assets'))} |")
        out.append(f"| {name}: rows whose two values come from filings of different days; of them with {word} above total assets | {n(f('rows whose two values come from filings of different days'))}; {n(f(f'of those, rows with {word} above total assets'))} |")
        out.append(f"| {name}: of those rows, one filing holds both values; no filing holds both | {n(f('one filing holds both values'))}; {n(f('no single filing holds both values'))} |")
        out.append(f"| {name}: where one filing holds both, they are the table's two values; at least one differs | {n(f('one filing holds both values, and they are the two values of the table'))}; {n(f('one filing holds both values, and at least one differs from the table'))} |")
        out.append(f"| {name}: rows with {word} above total assets for which one filing holds both; of them no longer above when both are taken from that filing | {n(f(f'one filing holds both values, {word} was above total assets in the table'))}; "
                   f"{n(f(f'of those, {word} is no longer above total assets when both are taken from that filing'))} |")
    # table 6: the checks on the tables after the removal
    tables_read, cols, lines, found, by_design = grab(columns, r"^A \| tables read (\d+) \| columns (\d+) \| rows (\d+) \| findings of tests A1 to A5 (\d+) \| of the table's own way of writing, not counted (\d+)")
    faults = len(re.findall(r"^FAULT ", columns, flags=re.M))
    total, = grab(columns, r"^total \| findings (\d+)")
    out.append(f"| Column check on the tables in force after the removal | {n(tables_read)} tables, {n(lines)} rows; findings {n(total)} (the cell with two dates, counted twice); faults in the price table {n(faults)} |")
    s1, = grab(raw, r"^S1 item values \| verified \| the fact stands in the SEC's file[^|]*\| (\d+)")
    s2, = grab(raw, r"^S2 profit \| verified \| a fact with the same unit[^|]*\| (\d+)")
    economy = sum(int(count) for count in re.findall(r"^E economy measures \| verified \|[^|]*\| (\d+)", raw, flags=re.M))
    key = sum(int(count) for count in re.findall(r"^K symbol key \| verified \|[^|]*\| (\d+)", raw, flags=re.M))
    corrected, = grab(raw, r"^T values from report text \| verified \| a value corrected by the student's table of corrections[^|]*\| (\d+)")
    not_verified, = grab(raw, r"^total \| entries not verified (\d+)")
    out.append(f"| Lookup in the raw files after the removal | item values {n(s1)}; profit figures {n(s2)}; economy values {n(economy)}; key rows {n(key)}; values corrected by the table of corrections {n(corrected)}; entries not verified {n(not_verified)} |")
    left = output("left, run of")
    companies_r1, training, test, economies, top, with_file, files, with_rows, months = grab(left, r"^left \| R1[^|]*\| companies (\d+) \| training side (\d+) \| test side (\d+) \| home economies (\d+): ([^|]+) \| with a price file on disk (\d+) \| price files (\d+) \| with a row in the price table before (\d+) \| their months (\d+)")
    out.append(f"| The {n(companies_r1)} companies of R1 | {n(training)} on the training side, {n(test)} on the test side; {n(economies)} home economies, most of them in {top.strip()}; {n(with_file)} have a price file on disk ({n(files)} files), and their {n(months)} months left the price table |")
    names = re.findall(r"^left \| R2 \| company (\d+) \| ([^|]+) \| (.+)$", left, flags=re.M)
    out.append(f"| The {n(len(names))} companies of R2 | " + "; ".join(f"{name.strip()} ({company}): {evidence.replace('C08 total: purchase obligations, fiscal year end ', '').strip()}" for company, name, evidence in names) + " |")
    not_covered, listed = grab(left, r"^left \| all rules \| not covered now (\d+) of (\d+)")
    out.append(f"| Companies of the list that are not covered now | {n(not_covered)} of {n(listed)} |")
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
        built = [row[:3] + re.sub(r"(\d)", lambda match: str((int(match.group(1)) + 1) % 10), row[3:], count=1) for row in built]
    note = NOTE.read_text(encoding="utf-8")
    # sentences of the note that state a number outside its tables: each is built here from the same outputs, or from the table it speaks of
    years = output("years, second run")
    short = sum(int(grab(years, rf"^years \| {re.escape(label)} \| (\d+)")[0]) for label in ("gap: 1 to 10 days (one fiscal year under two end dates)", "gap: 11 to 349 days (a shorter year or a changed fiscal year)"))
    sizes = (HERE.parent / "2026-11-27 Philippines, missing economy data, progress and cost" / "sizes in U.S. dollars of companies that report in another currency.tsv").read_text(encoding="utf-8").splitlines()
    column = sizes[0].split("\t").index("largest_total_assets_usd")
    converted = sum(1 for line in sizes[1:] if line.split("\t")[column] != "")
    built += [f"In {n(short)} places two fiscal year ends of one company lie less than 350 days apart.", f"({n(len(sizes) - 1)} companies, {n(converted)} converted)"]
    if arguments.plant_error_in_rows:
        built[-2:] = [re.sub(r"(\d)", lambda match: str((int(match.group(1)) + 1) % 10), row, count=1) for row in built[-2:]]
    missing = [row for row in built if row not in note]
    for row in missing:
        print(f"MISSING | {row[:150]}")
    print(f"rows built from the outputs {len(built)} | rows that the note does not hold word for word {len(missing)}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
