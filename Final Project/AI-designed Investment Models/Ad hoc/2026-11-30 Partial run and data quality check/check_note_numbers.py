#!/usr/bin/env python3
"""Builds the rows of the result tables of `note (written by the AI, 2026-11-30).md` from the saved outputs of this folder's programs, and requires that the note holds every row word for word.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (decision record, entries 451 and 454). It reads the saved outputs and the note and changes nothing. It does not run the programs again: it shows that the note says what the programs printed,
not that the programs are right. Each program of this folder has its own test that it can fail (`--plant-error`); the output of those tests is saved beside the others.

Run from the variant folder:
  python -I -B "Ad hoc/2026-11-30 Partial run and data quality check/check_note_numbers.py" [--print-rows] [--plant-error-in-rows]
--print-rows prints the rows as the note must hold them. --plant-error-in-rows raises the last digit of the first number of every row before the comparison: every row must then be reported as missing.
Bounds: the outputs are some hundreds of lines each. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOTE = HERE / "note (written by the AI, 2026-11-30).md"


def output(beginning: str) -> str:
    """The text of the one saved output whose name begins with `beginning`."""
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
    """A whole number with commas between groups of three digits. Pure."""
    return f"{int(value):,}"


def rows() -> list[str]:
    resources = output("resources left, run of 2026-11-30 18.56")
    comparison = output("comparison of the partial run of 18.57")
    run = output("partial run of 2026-11-30 18.57")
    hashes = output("gate verify, every accepted download hashed again")
    columns = output("column check, third run")
    raw = output("verification against the raw files, second run")
    asked = output("sources asked again, run of 2026-11-30")
    planted = output("planted errors, every check shown to fail")
    out = []
    # table 1: resources
    month, hour, day, now = grab(resources, r"^requests \| Tiingo \| limits.*left: new symbols this month (\d+) \| requests this hour (\d+) \| requests in 24 hours (\d+) \| requests now (\d+)")
    opens, = grab(resources, r"^requests \| Tiingo \| a request for a new symbol is possible by the tool's count from ([\d\- :]+) \|")
    out.append(f"| First price provider (Tiingo) | new symbols left in the month {n(month)}; requests left in the hour {n(hour)} and in 24 hours {n(day)}; requests for a new symbol possible now: {n(now)} | from {opens} |")
    day2, now2 = grab(resources, r"^requests \| Alpha Vantage \| limits.*requests in 24 hours (\d+) \| requests now (\d+)")
    opens2, = grab(resources, r"^requests \| Alpha Vantage \| a request for a new symbol is possible by the tool's count from ([\d\- :]+) \|")
    out.append(f"| Second price provider (Alpha Vantage) | requests left in 24 hours {n(day2)}; possible now: {n(now2)} | from {opens2} |")
    on_disk, complete = grab(resources, r"^stage 12 \| lines of the list of economy files by their first word \{'complete': (\d+), 'on disk': (\d+)\}")[::-1]
    out.append(f"| Economy files of stage 12 | {n(on_disk)} files on disk and {n(complete)} sets of pages complete; none missing | nothing to fetch |")
    free, above = grab(resources, r"^disk \| free bytes \d+ \| free GiB ([\d.]+) \|.*room above the reserve GiB ([\d.]+)")
    out.append(f"| Disk | {free} GiB free, {above} GiB above the 3 GiB that the gate keeps free | enough |")
    memory, = grab(resources, r"^memory \| MemAvailable MiB (\d+)")
    out.append(f"| Working memory | {n(memory)} MiB available; the project's programs run under a cap of 3,906 MiB | enough |")
    loops, stop = grab(resources, r"^loops \| processes running the loop (\d+) \| file named STOP in the tables' folder (\w+)")
    out.append(f"| Fetch loop | {n(loops)} running; a file named STOP: {stop} | free |")
    # table 2: the partial run
    seconds = re.findall(r"^ran \| (stage \d+) \| (\S+ ?\w*) \| exit code (\d+) \| seconds (\d+)", run, flags=re.M)
    out.append("| Stages run again | " + "; ".join(f"{stage}, {program}: {n(time)} seconds, exit code {code}" for stage, program, code, time in seconds) + " |")
    tables = re.findall(r"^compare \| [^|]+ \| [^|]+ \| lines in force (\d+) \| lines built again (\d+) \| lines that differ (\d+) \| the two files have the same bytes (\w+)", comparison, flags=re.M)
    out.append(f"| Tables compared line by line | {n(len(tables))}; with a differing line: {n(sum(int(t[2]) > 0 for t in tables))}; with the same bytes: {n(sum(t[3] == 'yes' for t in tables))}; lines in all: {n(sum(int(t[0]) for t in tables))} |")
    records = re.findall(r"^compare \| [^|]+ \| [^|]+ \| record \| keys that differ and should not (\w+)", comparison, flags=re.M)
    out.append(f"| Records of the runs compared | {n(len(records))}; with a key that differs and should not: {n(sum(r != 'none' for r in records))} |")
    # table 3: the raw files
    same, differing, missing, deleted = grab(hashes, r"^verified \| same (\d+) \| differing (\d+) \| missing (\d+) \| deleted on record (\d+)")
    out.append(f"| Downloaded files hashed again | {n(same)} have the hash recorded at their download; {n(differing)} differ; {n(missing)} are missing; {n(deleted)} more are on record as deleted |")
    # table 4: columns
    tables_read, cols, lines, found, by_design = grab(columns, r"^A \| tables read (\d+) \| columns (\d+) \| rows (\d+) \| findings of tests A1 to A5 (\d+) \| of the table's own way of writing, not counted (\d+)")
    a1 = len(re.findall(r"^finding \|[^|]*\| A1 ", columns, flags=re.M))
    a2 = len(re.findall(r"^finding \|[^|]*\| A2 ", columns, flags=re.M))
    out.append(f"| A. Every table of the pipeline | {n(tables_read)} tables, {n(cols)} columns, {n(lines)} rows; rows with another number of cells than the heading: {n(a1)}; empty or repeated names in a heading: {n(a2)}; findings: {n(found)}, both about one cell; ways of writing of a table that the check names with their reason: {n(by_design)} |")
    tiingo, alpha = grab(columns, r"^B \| price files of Tiingo \| price table \| (\d+)")[0], grab(columns, r"^B \| price files of Alpha Vantage \| price table \| (\d+)")[0]
    other_t, other_a = grab(columns, r"^B \| price files of Tiingo \| no price table \(another answer of the provider\) \| (\d+)")[0], grab(columns, r"^B \| price files of Alpha Vantage \| no price table \(another answer of the provider\) \| (\d+)")[0]
    price_rows, price_findings = grab(columns, r"^B \| rows of prices read from the price files (\d+) \| findings of tests B1 to B4 (\d+)")
    out.append(f"| B. Every price file as downloaded | {n(tiingo)} price tables of the first provider and {n(alpha)} of the second, {n(price_rows)} rows; findings: {n(price_findings)}; answers on disk that are no price table: {n(int(other_t) + int(other_a))} |")
    ratio = re.findall(r"^C1 \| (C1\d)_\w+ from .* \| rows compared (\d+) \| rows that differ (\d+) \| filled although an input is empty or zero (\d+) \| empty although both inputs stand in one currency (\d+) \| empty by the builder's rule, the two inputs being in different currencies (\d+)", columns, flags=re.M)
    out.append("| C1. Four built columns of the company table computed again | " + "; ".join(f"{name}: {n(compared)} rows, {n(differ)} differ" for name, compared, differ, _f, _e, _c in ratio) + f"; cells left empty because the two inputs are in different currencies: {n(sum(int(r[5]) for r in ratio))}; other unexplained cells: {n(sum(int(r[3]) + int(r[4]) for r in ratio))} |")
    two_rows, two_companies = grab(columns, r"^C1 \| rows of the company table with a ratio left empty because its two inputs are in different currencies (\d+) \| companies (\d+)")
    out.append(f"| C1. Rows with inputs in two currencies | {n(two_rows)} rows of {n(two_companies)} companies |")
    p02, = grab(columns, r"^count \| C2 P02 cells equal to the value computed again \| (\d+)")
    p01, = grab(columns, r"^count \| C2 P01 cells equal to the value computed again \| (\d+)")
    p01_empty, = grab(columns, r"^count \| C2 P01 cells empty by the builder's text[^|]*\| (\d+)")
    unusable, = grab(columns, r"^count \| C2 periods not usable[^|]*\| (\d+)")
    table_rows, = grab(columns, r"^count \| rows of the price table \| (\d+)")
    pairs, = grab(columns, r"^count \| pairs of company and symbol with rows \| (\d+)")
    equal = dict(re.findall(r"^count \| C3 cells equal to the price file: (\w+) \| (\d+)", columns, flags=re.M))
    faults = len(re.findall(r"^FAULT ", columns, flags=re.M))
    out.append(f"| C2 and C3. The price table against the price files | {n(table_rows)} rows of {n(pairs)} pairs; equal to the file: traded price {n(equal['price_as_traded'])}, adjusted price {n(equal['adjusted_price'])}, dividend {n(equal['dividend_cash'])}, split factor {n(equal['split_factor'])}; "
               f"price changes computed again and equal: P02 {n(p02)}, P01 {n(p01)}; P01 cells empty by the builder's rule {n(p01_empty)}; periods that the builder's rule leaves empty {n(unusable)}; faults: {n(faults)} |")
    # table 5: entries against the raw files
    s1, = grab(raw, r"^S1 item values \| verified \| the fact stands in the SEC's file[^|]*\| (\d+)")
    s2, = grab(raw, r"^S2 profit \| verified \| a fact with the same unit[^|]*\| (\d+)")
    s2c, = grab(raw, r"^S2 profit \| verified \| calculated from several facts[^|]*\| (\d+)")
    s3a, = grab(raw, r"^S3 company table \| verified \| a level cell is the item table's value \| (\d+)")
    s3b, = grab(raw, r"^S3 company table \| verified \| the profit cell is the profit table's value and method \| (\d+)")
    not_verified, = grab(raw, r"^total \| entries not verified (\d+)")
    out.append(f"| S1. Item values of stage 6 against the SEC's file of tagged facts | {n(s1)} rows: the same tag, unit, end date, value, date filed and form |")
    out.append(f"| S2. Profit of stage 4 against the same file | {n(s2)} rows with the same unit, end date, value, date filed and form; {n(s2c)} rows calculated from several facts and not looked up |")
    out.append(f"| S3. Company table of stage 14 against the tables of stages 4 and 6 | {n(s3a)} level cells and {n(s3b)} profit cells equal |")
    economy = dict(re.findall(r"^E economy measures \| verified \| (\w[\w ]*): equal \| (\d+)", raw, flags=re.M))
    again = sum(int(count) for count in re.findall(r"^E economy measures \| verified \| computed here: equal[^|]*\| (\d+)", raw, flags=re.M))
    out.append("| E. Economy measures of stage 14 against their raw files | " + "; ".join(f"{source} {n(economy[source])}" for source in ("BIS", "DBnomics", "IMF", "BEA", "World Bank")) + f"; computed again by the builder's rule and equal {n(again)}; in all {n(sum(int(v) for v in economy.values()) + again)} rows |")
    current, = grab(raw, r"^K symbol key \| verified \| current:[^|]*\| (\d+)")
    ended, = grab(raw, r"^K symbol key \| verified \| ended:[^|]*\| (\d+)")
    out.append(f"| K. Key from symbols to companies against the two raw lists | {n(current)} current symbols stand in the SEC's list with their company number and exchange; {n(ended)} ended symbols stand in the list of delisted stocks with their name and both dates |")
    t_plain, = grab(raw, r"^T values from report text \| verified \| the number stands in the text of the company's report \| (\d+)")
    t_loose, = grab(raw, r"^T values from report text \| verified \| the digits stand in the text with other separators[^|]*\| (\d+)")
    t_zero, = grab(raw, r"^T values from report text \| verified \| the number is zero; a zero is not searched for \| (\d+)")
    t_none, = grab(raw, r"^T values from report text \| verified \| a row without a number[^|]*\| (\d+)")
    out.append(f"| T. Values read from report text against the text | {n(t_plain)} numbers stand in the text as printed; {n(t_loose)} stand with other separators; {n(t_zero)} are zeros, not searched for; {n(t_none)} rows have no number |")
    out.append(f"| Entries not verified by these lookups | {n(not_verified)} |")
    drawn, with_manifest, with_hash = grab(raw, r"^sample \| entries drawn (\d+) \|.*with a row in the download manifest (\d+) \| whose file has the recorded hash (\d+)")
    out.append(f"| Sample traced one by one | {n(drawn)} entries; {n(with_manifest)} come from a downloaded file, and all {n(with_hash)} of those files have the hash recorded at their download |")
    # table 6: the sources asked again
    totals = dict((label, int(count)) for label, count in re.findall(r"^total \| (.+) \| (\d+)$", asked, flags=re.M))
    made, = grab(asked, r"^requests made (\d+)")
    same_answers = sum(count for label, count in totals.items() if label.startswith(("the source's answer of today holds the same", "the source's list of today holds the symbol")))
    no_answer = totals.get("the source did not give a file that the gate accepted", 0)
    skipped = sum(count for label, count in totals.items() if label.startswith("not asked again"))
    other = sum(totals.values()) - same_answers - no_answer - skipped
    out.append(f"| Sources asked again for the sampled entries | {n(made)} requests; entries with the same answer today: {n(same_answers)}; entries without an answer: {n(no_answer)}; entries with another answer: {n(other)}; entries not asked again: {n(skipped)} |")
    # table 7: the checks shown to fail
    blocks = [block for block in planted.split("=== ") if block.strip()]
    failing = sum(1 for block in blocks if re.search(r"^(finding|FAULT|.*NOT VERIFIED)|rows that differ [1-9]", block, flags=re.M))
    second = output("planted error of the key, second trial")
    out.append(f"| Planted errors | {n(len(blocks))} trials, one for each planted error; trials in which the program reported the error: {n(failing)}; the trial that reported nothing, repeated after its planted error was corrected, reported {n(len(re.findall(r'NOT VERIFIED', second)))} errors |")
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
        built = [re.sub(r"(\d)(?=\D*$|\D)", lambda match: str((int(match.group(1)) + 1) % 10), row, count=1) for row in built]
    note = NOTE.read_text(encoding="utf-8")
    missing = [row for row in built if row not in note]
    for row in missing:
        print(f"MISSING | {row[:150]}")
    print(f"rows built from the outputs {len(built)} | rows that the note does not hold word for word {len(missing)}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
