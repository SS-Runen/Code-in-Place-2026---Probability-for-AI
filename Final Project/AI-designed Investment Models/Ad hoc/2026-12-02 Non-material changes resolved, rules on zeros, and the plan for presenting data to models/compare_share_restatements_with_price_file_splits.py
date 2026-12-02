#!/usr/bin/env python3
"""Compares the ratio by which an annual report restates the share count of the year before (stage 16, column share_count_restated_in_this_report_by) with the split factors of the price files, where both exist.

Written by the AI (Claude Fable 5.2) on 2026-12-02 (decision record, entries 533 and 534), as a check of the rule that reads a split from a restated share count. It reads tables and writes nothing.
TRAINING SIDE ONLY: every count below is of companies of the training side of the master split (the student's rule of entry 144: nothing measured on the test side may steer a choice).

What is compared. For two rows of one company that follow each other, the report of the later row was filed after the report of the earlier one. A split that took effect between the two filings is
restated in the later report. The price table holds a split factor for each month of a price file of the first provider. A pair of rows is compared if its company has a split factor for every month
from the month of the earlier filing to the month of the later filing. Each pair falls into one of three cases, by what the price file shows:
  BETWEEN   a split in a month strictly between the two filing months: it took effect between the two filings, so the later report should restate the count;
  AT AN END a split only in one of the two filing months: it may lie before the earlier filing or after the later one, so the price file does not say whether the later report should restate;
  NONE      no split in any of these months.
The ratio AGREES with the price file if it lies within TOLERANCE of the product of the factors strictly between the two filing months, taken alone or with the factor of either filing month.
A ratio of about 1000, 0.001, a million or a millionth is a change of the scale in which a count is tagged, not a split.
S1  the pairs of each case, by what the report does.
S2  the rows with a ratio other than 1, and the most frequent ratios.
Output: labels and data only.
"""
import csv
import gzip
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
PRICES = PROJECT / "Processed data" / "Tables of measures" / "month-end prices and price changes.tsv.gz"
COMPANY_TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
ADJUSTED = PROJECT / "Processed data" / "Non-material changes" / "company measures adjusted for non-material changes.tsv"
TOLERANCE = 0.02   # a share of the larger of the two numbers


def months_between(first: str, last: str) -> list[str]:
    """The months 'YYYY-MM' from one month to another, both counted. Pure."""
    year, month, result = int(first[:4]), int(first[5:7]), []
    while f"{year:04d}-{month:02d}" <= last:
        result.append(f"{year:04d}-{month:02d}")
        year, month = (year, month + 1) if month < 12 else (year + 1, 1)
    return result


splits: dict[str, dict[str, float]] = defaultdict(dict)
with gzip.open(PRICES, "rt", encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] == "training" and row["split_factor"] != "":
            splits[row["company_number"]][row["month"]] = float(row["split_factor"])
filed: dict[tuple[str, str], str] = {}
with open(COMPANY_TABLE, encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] == "training":
            filed[(row["company_number"], row["fiscal_year_end"])] = row["date_filed"]
rows: list[tuple[str, str, str]] = []
with open(ADJUSTED, encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] == "training":
            rows.append((row["company_number"], row["fiscal_year_end"], row["share_count_restated_in_this_report_by"]))

outcomes: Counter = Counter()
ratios: Counter = Counter()
other_than_one = 0
for (company, end, text), (company_before, end_before, _text) in zip(rows[1:], rows[:-1]):
    if text == "":
        continue
    ratio = float(text)
    if ratio != 1:
        other_than_one += 1
        ratios[f"{ratio:.3g}"] += 1
    if company != company_before or company not in splits:
        continue
    earlier, later = filed.get((company_before, end_before), ""), filed.get((company, end), "")
    if not earlier or not later or earlier[:7] >= later[:7]:
        continue
    months = months_between(earlier[:7], later[:7])
    factors = splits[company]
    if not all(month in factors for month in months):
        outcomes["the price file lacks a split factor for a month between the two filings: not compared"] += 1
        continue
    inner = 1.0
    for month in months[1:-1]:
        inner *= factors[month]
    products = {inner * first * last for first in (1.0, factors[months[0]]) for last in (1.0, factors[months[-1]])}
    between = abs(inner - 1) > 1e-9
    at_an_end = not between and (abs(factors[months[0]] - 1) > 1e-9 or abs(factors[months[-1]] - 1) > 1e-9)
    case = "BETWEEN: a split between the two filings" if between else "AT AN END: a split only in a filing month" if at_an_end else "NONE: no split in the price file"
    agrees = any(abs(product - ratio) <= TOLERANCE * max(product, ratio) for product in products)
    scale = any(abs(ratio / power - 1) < TOLERANCE for power in (1000.0, 0.001, 1e6, 1e-6))
    if ratio == 1:
        what = "the report restates nothing (ratio 1)"
    elif scale:
        what = "a ratio of a change of scale (about 1000, 0.001, a million or a millionth)"
    elif agrees and (between or at_an_end):
        what = "the ratio agrees with the split"
    elif agrees:
        what = "a ratio within 2 percent of 1, but outside the share count tolerance"
    else:
        what = "another ratio"
    outcomes[f"{case} | {what}"] += 1
compared = sum(count for label, count in outcomes.items() if "not compared" not in label)
print(f"S1 | training-side pairs of rows that follow each other, of companies with split factors for every month between the two filings | {compared}")
for label, count in sorted(outcomes.items()):
    print(f"S1 | {label} | {count}")
print(f"S2 | training-side rows whose report restates the share count of the row before by a ratio other than 1 | {other_than_one}")
print("S2 | the ten most frequent ratios, written with three significant digits | " + ", ".join(f"{ratio}: {count}" for ratio, count in ratios.most_common(10)))
sys.exit(0)
