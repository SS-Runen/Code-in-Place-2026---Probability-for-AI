#!/usr/bin/env python3
"""Which values of the report-text tables stand without a scale, which measures they leave empty, what on disk can give each of them a scale, and how many companies with every business measure hold such a value.

Written by the AI (Claude Opus 5.5) on 2026-12-01 for the student's questions of the afternoon (decision record, entry 479): "What values have no scale and what measures do they affect? Can they be scaled to compare
properly with other items in the data set? Out of companies on which enough information to calculate all business measures has been collected, how many of those have values with no scale?"
Reads only files on disk and sends no request; writes nothing but its output (and, with --write-table, the table of evidence named below).

Inputs:
  `Processed data/Tables of measures/company values from report text.tsv` (the long table in force) and `company measures from report text.tsv` (the table by company and year);
  the text run of 2026-11-26: `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/accepted values.tsv` (with the row of the report each value stands on) and its `answers/` (the agents' answers, with their row);
  the reading again of 2026-12-01: `Processed data/Values from report text/liabilities read again on 2026-12-01/candidate rows.tsv` and `chosen values.tsv` (the same report as the text run's for each of the 927 companies);
  `Processed data/Tables of measures/company measures by fiscal year.tsv` (only to count the companies of the tagged facts that have all four business measures).
Row numbers: the text run and the agents number the rows of a report from 1, the reader of 2026-12-01 from 0 (position); the same row of the same report is row = position + 1 (seen for every sample compared on 2026-12-01).

A value "without a scale" is a printed number whose scale is not one of units, thousands, millions or billions; it has no level in units. The evidence searched for each, in this order (the first that gives one scale is taken):
  E1 the same row of the same report read with words on the scale: by an agent (its answer names the row) or by the reader of 2026-12-01 (its candidate row at that position);
  E2 the same statement of the same report: another row of the same document, under a statement heading of the same kind and at most 150 rows away (the reader's span of a balance sheet), read with words on the scale
     by the reader or by an agent, all such rows agreeing on one scale;
  E3 the same amount elsewhere in the same report: another row of the same item read with words on the scale whose amount in units equals this printed number times exactly one of the four scales, to within half of
     the coarser unit;
  E4 the balance of the same balance sheet in printed numbers: total liabilities plus equity equal total assets to within 2 printed units (or current plus non-current liabilities equal total liabilities), and one of the
     other numbers of that sum has a known scale.
  Else the scales that the size alone allows are counted (a total above 10 trillion, or a flow above 2 trillion, in the currency's units is taken as impossible), and the value has no scale from the files.
Business measures: the project's term (`Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`, section 0.1 and section 7): return on assets (C14), return on equity (C15),
equity against total assets (C16) and free cash flow against total assets (C13 / C02). In the table from report text they need net income, total assets, equity, cash from operations and capital expenditure of one row.
Run from the variant folder: python -I -B "<this file>" [--write-table] [--tables-folder <folder>]          Output: labels and data only.
--tables-folder: another folder that holds the three company tables (for the tables of an earlier build, set aside under a name that says why); by default the tables in force.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TABLES = PROJECT / "Processed data" / "Tables of measures"
LONG = TABLES / "company values from report text.tsv"
WIDE = TABLES / "company measures from report text.tsv"
MAIN = TABLES / "company measures by fiscal year.tsv"
TEXT_RUN = PROJECT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports" / "spot checks"
READ_AGAIN = PROJECT / "Processed data" / "Values from report text" / "liabilities read again on 2026-12-01"
EVIDENCE_TABLE = HERE / "values without a scale and the evidence for their scale.tsv"
SCALES = {"units": 1.0, "thousands": 1e3, "millions": 1e6, "billions": 1e9}
STATEMENT_SPAN = 150
LEVEL_ITEMS = ("total_assets", "total_liabilities_and_equity", "equity", "physical_assets", "total_liabilities", "current_liabilities", "noncurrent_liabilities")
LARGEST_LEVEL, LARGEST_FLOW = 1e13, 2e12
STATEMENT_OF = {"total_assets": "BS", "total_liabilities_and_equity": "BS", "equity": "BS", "physical_assets": "BS", "total_liabilities": "BS", "current_liabilities": "BS", "noncurrent_liabilities": "BS",
                "net_income": "IS", "revenue": "IS", "interest_or_investment_income": "IS", "cash_from_operations": "CF", "capital_expenditure": "CF"}   # the statement each item belongs to, as in the reader's ITEMS
BUSINESS_ITEMS = ("net_income", "total_assets", "equity", "cash_from_operations", "capital_expenditure")
COLUMN_OF_ITEM = {"net_income": "C01_net_income", "total_assets": "C02_total_assets", "equity": "C03_equity", "cash_from_operations": "C04_cash_from_operations", "capital_expenditure": "C07_capital_expenditure_as_read",
                  "revenue": "C11_revenue", "physical_assets": "C12_physical_assets", "total_liabilities": "H03_total_liabilities_as_read", "current_liabilities": "C17_current_liabilities_as_read",
                  "noncurrent_liabilities": "C18_noncurrent_liabilities_as_read", "total_liabilities_and_equity": "(no column: a helper of the reader, H01)", "interest_or_investment_income": "(no column: a helper of the reader, H02)"}
BUILT_FROM = {"C13_if_capital_expenditure_is_its_absolute_value": ("cash_from_operations", "capital_expenditure"), "C14_return_on_assets": ("net_income", "total_assets"), "C15_return_on_equity": ("net_income", "equity"),
              "C16_equity_against_total_assets": ("equity", "total_assets"), "H03_total_liabilities_calculated_as_total_assets_less_equity": ("total_assets", "equity"),
              "C18_noncurrent_liabilities_calculated_as_total_less_current": ("total_liabilities", "current_liabilities")}
RATIOS = ("C14_return_on_assets", "C15_return_on_equity", "C16_equity_against_total_assets")


def number(text: str) -> float | None:
    """A number as the tables write it ('1,234.5', '-62'); None for no number. Pure."""
    try:
        return float(text.replace(",", "").strip())
    except (ValueError, AttributeError):
        return None


def table(path: Path, escaped: bool = False):
    with open(path, encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE, **({"escapechar": "\\"} if escaped else {}))


def one_scale(scales) -> str | None:
    """The scale if every scale given is the same known one; None otherwise. Pure."""
    known = {scale for scale in scales if scale in SCALES}
    return known.pop() if len(known) == 1 else None


def same_amount_scale(printed: float, others: list[tuple[float, str]]) -> str | None:
    """E3: the one scale s for which printed x s equals the amount in units of another reading of the same item (number, scale) to within half of the coarser unit; None if no scale or more than one fits. Pure."""
    fits = set()
    for other, other_scale in others:
        if other_scale not in SCALES or other == 0 or printed == 0:
            continue
        for scale, factor in SCALES.items():
            if abs(printed * factor - other * SCALES[other_scale]) <= max(factor, SCALES[other_scale]) / 2:
                fits.add(scale)
    return fits.pop() if len(fits) == 1 else None


def possible_scales(item: str, printed: float) -> list[str]:
    """The scales that the size of a value allows (see the program's text). Pure."""
    bound = LARGEST_LEVEL if item in LEVEL_ITEMS else LARGEST_FLOW
    return [scale for scale, factor in SCALES.items() if abs(printed) * factor <= bound]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--write-table", action="store_true", help="also write the table of evidence beside this program (refuses if it exists)")
    parser.add_argument("--tables-folder", default=str(TABLES), help="the folder of the three company tables; by default the tables in force")
    arguments = parser.parse_args(argv)
    folder = Path(arguments.tables_folder)
    long_table, wide_table, main_table = folder / LONG.name, folder / WIDE.name, folder / MAIN.name
    print(f"tables | {folder.name}")
    if arguments.write_table and EVIDENCE_TABLE.exists():
        print(f"refused | the table exists | {EVIDENCE_TABLE.name}")
        return 2

    values = list(table(long_table))
    companies = {row["company_number"] for row in values}
    # the text run's accepted values with their row (1-based), for the covered report-text companies
    accepted_rows: dict[tuple, list[int]] = defaultdict(list)
    for row in table(TEXT_RUN / "accepted values.tsv"):
        if row["cik"] in companies:
            accepted_rows[(row["cik"], row["item"], row["year"], number(row["number"]))].append(int(row["row"]))
    # the agents' answers: (company) -> [(row, item, number, scale)]
    agents: dict[str, list[tuple[int, str, float | None, str]]] = defaultdict(list)
    for path in sorted((TEXT_RUN / "answers").glob("*.tsv")):
        if path.stem not in companies:
            continue
        for row in table(path):
            row = {key: (value or "") for key, value in row.items() if key}
            if row.get("status") == "found" and row.get("row", "").strip().isdigit():
                agents[path.stem].append((int(row["row"]), row.get("item", ""), number(row.get("number_as_printed", "")), row.get("scale", "").strip().lower()))
    # the reader of 2026-12-01: candidate rows by company
    candidates: dict[str, list[dict]] = defaultdict(list)
    for row in table(READ_AGAIN / "candidate rows.tsv", escaped=True):
        if row["cik"] in companies and row["item"] != "shares":   # the cover's count of shares is no amount of a statement
            row["position"] = int(row["position"])
            row["first"] = number(row["numbers"].split()[0]) if row["numbers"].split() else None
            candidates[row["cik"]].append(row)
    chosen = {(row["cik"], row["item"]): row for row in table(READ_AGAIN / "chosen values.tsv", escaped=True) if row["cik"] in companies}

    def positions_of(value: dict) -> list[tuple[str, int]]:
        """[(document, position)] of the report row a value was read from; [] where it cannot be told."""
        company, item = value["company_number"], value["item"]
        if value["source"].startswith("accepted by the two program readers"):
            rows = accepted_rows.get((company, item, value["year"], number(value["number_with_its_sign"])), [])
            spots = []
            for row_number in rows:
                documents = {c["document"] for c in candidates[company] if c["position"] == row_number - 1 and c["item"] == item}
                spots += [(document, row_number - 1) for document in sorted(documents)] or [("", row_number - 1)]
            return spots
        if value["source"].startswith("read again on 2026-12-01"):
            picked = chosen.get((company, item))
            if picked is None:
                return []
            return sorted({(c["document"], c["position"]) for c in candidates[company] if c["item"] == item and c["row"] == picked["row"]})
        return []

    by_row = defaultdict(dict)   # (company, year) -> item -> the value as the long table gives it
    for value in values:
        by_row[(value["company_number"], value["year"])].setdefault(value["item"], value)

    def scale_by_evidence(company: str, item: str, year: str, printed: float | None, spots: list[tuple[str, int]], validating: bool = False) -> tuple[str | None, str]:
        """(scale, how) by E1 to E4 of the program's text; (None, '') if none gives one scale. validating=True leaves out E1 and every reading of the value's own row, so that a value with a known scale can be
        compared with what the other rows alone say (the validation printed below)."""
        own = {position for _document, position in spots} if validating else set()
        # E1: the same row read with words on the scale
        if spots and not validating:
            same = [(c["scale"], "the reader of 2026-12-01") for c in candidates[company] if c["item"] == item and any(c["position"] == position and (not document or c["document"] == document) for document, position in spots)]
            same += [(scale, "an agent") for row_number, agent_item, _n, scale in agents[company] if any(row_number == position + 1 for _document, position in spots)]
            found = one_scale(scale for scale, _by in same)
            if found:
                return found, f"E1 the same row of the report read with words on the scale, by {' and '.join(sorted({by for scale, by in same if scale == found}))}"
        # E2: the same statement read with words on the scale
        if spots:
            near = []
            for document, position in spots:   # rows of the same kind of statement as the item, in the same document, at most STATEMENT_SPAN rows away
                near += [(c["scale"], "the reader of 2026-12-01") for c in candidates[company] if c["position"] not in own and (not document or c["document"] == document) and abs(c["position"] - position) <= STATEMENT_SPAN and c["heading"] == STATEMENT_OF.get(item)]
                near += [(scale, "an agent") for row_number, agent_item, _n, scale in agents[company] if row_number - 1 not in own and abs(row_number - 1 - position) <= STATEMENT_SPAN and STATEMENT_OF.get(agent_item) == STATEMENT_OF.get(item)]
            found = one_scale(scale for scale, _by in near)
            if found:
                return found, f"E2 another row of the same statement read with words on the scale, by {' and '.join(sorted({by for scale, by in near if scale == found}))}"
        # E3: the same amount elsewhere in the report with words on the scale
        if printed is not None:
            others = [(c["first"], c["scale"]) for c in candidates[company] if c["position"] not in own and c["item"] == item and c["first"] is not None and c["scale"] in SCALES]
            others += [(n, scale) for row_number, agent_item, n, scale in agents[company] if row_number - 1 not in own and agent_item == item and n is not None and scale in SCALES]
            found = same_amount_scale(printed, others)
            if found:
                return found, "E3 the same amount elsewhere in the report, read with words on the scale"
        # E4: the balance of the same balance sheet in printed numbers
        if printed is not None:
            row = by_row[(company, year)]
            get = lambda name: (number(row[name]["number_with_its_sign"]), row[name]["scale"]) if name in row and row[name]["number_with_its_sign"] != "" else (None, "")
            for whole, parts in (("total_assets", ("total_liabilities", "equity")), ("total_liabilities", ("current_liabilities", "noncurrent_liabilities"))):
                members = (whole,) + parts
                if item not in members:
                    continue
                numbers = {name: get(name) for name in members}
                if any(numbers[name][0] is None for name in members) or abs(numbers[whole][0] - sum(numbers[name][0] for name in parts)) > 2:
                    continue
                found = one_scale(numbers[name][1] for name in members if name != item)
                if found:
                    return found, "E4 the balance of the same balance sheet in printed numbers, with a known scale for another number of the sum"
        return None, ""

    counts, evidence_rows = Counter(), []
    without: list[dict] = [value for value in values if value["number_with_its_sign"] != "" and value["value_in_units"] == ""]
    for value in without:
        company, item, printed = value["company_number"], value["item"], number(value["number_with_its_sign"])
        source = "text run of 2026-11-26" if value["source"].startswith("accepted") else ("read again on 2026-12-01" if value["source"].startswith("read again") else value["source"])
        counts[("values without a scale", source, item)] += 1
        spots = positions_of(value)
        found, how = scale_by_evidence(company, item, value["year"], printed, spots)
        allowed = possible_scales(item, printed) if printed is not None else []
        counts[("scales that the size allows", source, str(len(allowed)))] += 1
        if found is None:
            how = "no scale from the files" + (" (the size allows only " + allowed[0] + ")" if len(allowed) == 1 else "")
        counts[("evidence", source, how.split(" (")[0] if found is None else how)] += 1
        if found is None and len(allowed) == 1:
            counts[("only one scale by size", source, allowed[0])] += 1
        if found:
            counts[("scale found", source, found)] += 1
        evidence_rows.append({"company_number": company, "year": value["year"], "item": item, "source": source, "number_as_printed": value["number_with_its_sign"], "scale_found": found or "", "how": how,
                              "scales_the_size_allows": " ".join(allowed), "rows_of_the_report": " ".join(f"{document or '?'}:{position + 1}" for document, position in spots)})

    # validation: values whose scale is known (words on the scale found by a program reader, or an agent's scale), put through E2 to E4 without their own row; does the scale found agree?
    agent_rows = {(company, item, n, scale): row_number for company, answers in agents.items() for row_number, item, n, scale in answers}
    for value in values:
        if value["value_in_units"] == "" or value["scale"] not in SCALES or value["item"] not in STATEMENT_OF:
            continue
        company, item, printed = value["company_number"], value["item"], number(value["number_with_its_sign"])
        if value["source"].startswith("spot check by an agent"):
            row_number = agent_rows.get((company, item, abs(printed) if printed is not None else None, value["scale"])) or agent_rows.get((company, item, printed, value["scale"]))
            spots = [("", row_number - 1)] if row_number else []
            kind = "an agent's scale"
        else:
            spots = positions_of(value)
            kind = "words on the scale found by the program readers" if value["source"].startswith("accepted") else "words on the scale found by the reader of 2026-12-01"
        if not spots:
            counts[("validation", kind, "no row of the report known: not validated")] += 1
            continue
        found, how = scale_by_evidence(company, item, value["year"], printed, spots, validating=True)
        verdict = "no scale from the other rows" if found is None else ("agrees" if found == value["scale"] else f"DIFFERS ({found} for {value['scale']})")
        counts[("validation", kind, (how.split(",")[0] if found else "") + (" | " if found else "") + verdict)] += 1
    # calibration: on the rows that an agent read with a scale and the reader of 2026-12-01 read without words on the scale, which scale did the agent give?
    for company, answers in agents.items():
        positions = {(c["position"], c["item"]): c["scale"] for c in candidates[company]}
        for row_number, agent_item, _n, scale in answers:
            reader_scale = positions.get((row_number - 1, agent_item))
            if reader_scale is not None and scale in SCALES:
                counts[("the same row read by an agent and by the reader of 2026-12-01", "reader: " + (reader_scale if reader_scale in SCALES else "not stated"), "agent: " + scale)] += 1
    # what the values without a scale leave empty in the table by company and year
    wide = list(table(wide_table))
    held_without: dict[tuple[str, str], set[str]] = defaultdict(set)
    held: dict[tuple[str, str], set[str]] = defaultdict(set)
    for value in values:
        if value["number_with_its_sign"] != "":
            held[(value["company_number"], value["year"])].add(value["item"])
            if value["value_in_units"] == "":
                held_without[(value["company_number"], value["year"])].add(value["item"])
    for row in wide:
        key = (row["company_number"], row["year_as_named_in_the_text_run"])
        for item in held_without.get(key, ()):
            column = COLUMN_OF_ITEM.get(item, item)
            counts[("rows of the table by company and year whose column is empty because its value has no scale", column, "")] += row.get(column, "") == "" if column in row else 1
        for column, items in BUILT_FROM.items():
            if column in RATIOS:   # since 16:39 on 2026-12-01 read from the table's own cell: the builder's rule for a ratio changed at 16:26 (entry 480), and this program does not repeat it
                if all(item in held[key] for item in items) and any(item in held_without.get(key, ()) for item in items):
                    state = "the table holds the ratio, built from printed numbers" if row.get(column, "") != "" else "the table holds no ratio"
                    counts[("ratios with an input without a scale", column, state)] += 1
            elif all(item in held[key] for item in items) and any(item in held_without.get(key, ()) for item in items):
                counts[("built levels left empty because an input has no scale", column, "")] += 1
        counts[("rows by scale_basis", row["scale_basis"] or "(empty: no value)", "")] += 1

    # companies with every business measure (all five items of one row printed), and those of them with a value without a scale
    complete_rows = {key for key in held if all(item in held[key] for item in BUSINESS_ITEMS)}
    complete_companies = {company for company, _year in complete_rows}
    in_units = {company for company, year in complete_rows if not any(item in held_without.get((company, year), ()) for item in BUSINESS_ITEMS)}
    with_any = {company for company in complete_companies if any(held_without.get(key) for key in held if key[0] == company)}
    with_in_complete_row = {company for company, year in complete_rows if any(item in held_without.get((company, year), ()) for item in BUSINESS_ITEMS)}
    only_without = {company for company in complete_companies if company not in in_units}
    print(f"report text | companies {len(companies)} | values {len(values)} | printed values without a scale {len(without)} | companies with one {len({v['company_number'] for v in without})}")
    print(f"report text | rows (company and year) with the five items of the four business measures printed {len(complete_rows)} | companies {len(complete_companies)}")
    print(f"report text | of those companies, with a value without a scale in any row and item {len(with_any)}")
    print(f"report text | of those companies, with one of the five items without a scale in a row that holds all five {len(with_in_complete_row)}")
    print(f"report text | of those companies, with a row that holds all five items with a scale (every business measure in units) {len(in_units)} | with no such row {len(only_without)}")
    # the tagged facts: companies with a row that holds all four business measures (no value there is without a scale: every tagged fact has its unit)
    main_companies, main_rows = set(), 0
    with open(main_table, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            assets = number(row["C02_total_assets"])
            if row["C13_free_cash_flow"] and assets and assets > 0 and row["C14_return_on_assets"] and row["C15_return_on_equity"] and row["C16_equity_against_total_assets"]:
                main_rows += 1
                main_companies.add(row["company_number"])
    print(f"tagged facts | rows with all four business measures {main_rows} | companies {len(main_companies)} | values without a scale 0 (every tagged fact carries its unit)")
    for key, count in sorted(counts.items()):
        print(" | ".join(part for part in key if part != "") + f" | {count}")
    if arguments.write_table:
        with open(EVIDENCE_TABLE, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, list(evidence_rows[0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(evidence_rows)
        print(f"written | {EVIDENCE_TABLE.name} | rows {len(evidence_rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
