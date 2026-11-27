#!/usr/bin/env python3
"""Join the two result tables of the profit text search and sort every company into a class. Written by the AI (Claude Fable 5.2)
on 2026-11-25 for the follow-up steps of the profit text search (decision record, entries 226 and 229).

Reads:  results.tsv and "results of the second fetch.tsv" (a company's row of the second fetch replaces its row of the first,
        unless the first row says "bottom line found").
Prints: one row per company: cik, group, name, outcome, class, the kept row that decided, form, date_filed, address.
Classes of a company whose outcome is "bottom line found":
  "plain bottom line"   at least one kept row is a name of the bottom line followed only by amounts (and allowed words such as
                        "for the year", "attributable to <owner>", "and comprehensive loss"), is not per share or per unit,
                        holds no percent sign, and holds an amount that is not a per-unit sized number
  "to be read"          no kept row passes; a person or the AI must read the kept rows
Pure functions; reads only the two tables named on the command line; writes only to standard output.
Run: python -I -B classify_text_search_results.py <results.tsv> <results of the second fetch.tsv>
"""
from __future__ import annotations

import csv
import re
import sys

NAME = re.compile(r"^\W{0,6}(?:consolidated\s+)?(?:net\s+\(?(?:income|loss|earnings|profit)\)?(?:\s*(?:/|and|or)?\s*\(?(?:income|loss|earnings|profit)\)?)?"
                  r"|(?:profit|loss|\(loss\)|income)(?:\s*/?\s*\(?(?:profit|loss)\)?)?\s+for\s+the\s+(?:year|period)"
                  r"|net\s+(?:increase|decrease)\s*(?:\(decrease\))?\s+in\s+net\s+assets\s+(?:resulting\s+)?from\s+operations|distributable\s+income)", re.I)
ALLOWED = re.compile(r"\(note[^)]*\)|\bfor the (?:year|period|years|periods)(?: ended)?\b|\band (?:total )?comprehensive (?:income|loss|\(loss\)|income \(loss\)|loss \(income\))\b"
                     r"|\b(?:attributable|applicable|available|allocated) to (?:the )?(?:company|parent|owners of the (?:company|parent)|common (?:stockholders|shareholders|stock|shares)|shareholders|stockholders|equity holders(?: of the (?:company|parent))?|controlling interests?|members|partners|unitholders)\b"
                     r"|\b(?:after|net of) (?:income )?tax(?:es)?\b|\bas reported\b|\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\b|\bmdash\b", re.I)
FORBIDDEN = ("per share", "per common share", "per unit", "per ads", "per ordinary share", "%")


def decides(row: str) -> bool:
    """True if the kept row is a plain bottom line by the rule in the text at the top."""
    low = row.lower()
    if any(word in low for word in FORBIDDEN):
        return False
    match = NAME.match(row)
    if not match:
        return False
    rest = ALLOWED.sub(" ", row[match.end():])
    if re.search(r"[A-Za-z]{3,}", rest):
        return False
    amounts = re.findall(r"\d[\d,]*(?:\.\d+)?", rest)
    return any("," in amount or ("." not in amount and len(amount) >= 3) or ("." in amount and len(amount.split(".")[0]) >= 2 and len(amount.split(".")[1]) == 1) for amount in amounts)


def main() -> int:
    csv.field_size_limit(10 ** 8)
    first, second = sys.argv[1], sys.argv[2]
    rows: dict[str, dict] = {}
    for path in (first, second):
        with open(path, newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                old = rows.get(row["cik"])
                if old is None or not old["outcome"].startswith("bottom line found"):
                    if old is not None:
                        row["group"], row["name"] = old["group"], old["name"]
                    rows[row["cik"]] = row
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(["cik", "group", "name", "outcome", "class", "deciding_or_kept_rows", "form", "date_filed", "address"])
    for cik, row in rows.items():
        outcome = row["outcome"]
        if outcome.startswith("bottom line found"):
            kept = [piece.split("] ", 1)[-1] for piece in row["first_rows_found"].split(" || ")]
            good = [piece for piece in kept if decides(piece)]
            writer.writerow([cik, row["group"], row["name"], "bottom line found", "plain bottom line" if good else "to be read", good[0] if good else " || ".join(kept), row["form"], row["date_filed"], row["address"]])
        else:
            writer.writerow([cik, row["group"], row["name"], "no bottom line found" if outcome.startswith("no bottom") else "not fetched", "", "words of an income statement: " + str(row["words_statement_of_operations_or_income"]), row["form"], row["date_filed"], row["address"]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
