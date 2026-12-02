#!/usr/bin/env python3
"""How long after a fiscal year its annual report was filed, and how old the newest filed fiscal year is in each company-month with a price: counts for decision D1 of the AI's plan of 2026-12-02.

Written by the AI (Claude Fable 5.2) on 2026-12-02 after the student's answer "Latest known by then" (decision record, entry 537). It reads the company table and the price table and writes nothing.
TRAINING SIDE ONLY: every count is of companies on the training side of the master split (the student's rule of entry 144: nothing measured on the test side may steer a choice).

F1  the rows of the company table with a day filed: the days from the fiscal year end to the day its report was filed (lower quartile, median, upper quartile, 90th and 99th percentile), and the
    share filed within 90, 120, 180 and 365 days.
F2  the company-months of the price table from 2010-01 to 2025-12: for each, the newest fiscal year of the company whose report was filed by the last day of the month, and the whole months
    from that fiscal year end to the end of the month. Counted: months without any filed fiscal year; months by the age of the newest filed fiscal year (up to 12, 13 to 18, 19 to 24, more than
    24 months). The age limit of the rule that the count of complete months used on 2026-12-02 was 24 months.
Output: labels and data only.
"""
import bisect
import calendar
import csv
import gzip
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
COMPANY_TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
PRICES = PROJECT / "Processed data" / "Tables of measures" / "month-end prices and price changes.tsv.gz"
import datetime as dt

delays: list[int] = []
filed_years: dict[str, list[tuple[str, str]]] = defaultdict(list)   # company -> [(day filed, fiscal year end)], training side
rows = with_day = 0
with open(COMPANY_TABLE, encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] != "training":
            continue
        rows += 1
        if not row["date_filed"]:
            continue
        with_day += 1
        delay = (dt.date.fromisoformat(row["date_filed"]) - dt.date.fromisoformat(row["fiscal_year_end"])).days
        delays.append(delay)
        filed_years[row["company_number"]].append((row["date_filed"], row["fiscal_year_end"]))
delays.sort()
quantile = lambda share: delays[min(len(delays) - 1, int(share * len(delays)))]
print(f"F1 | training-side rows of the company table | {rows} | with a day filed | {with_day}")
print(f"F1 | days from the fiscal year end to the day filed | lower quartile {quantile(0.25)} | median {quantile(0.5)} | upper quartile {quantile(0.75)} | 90th percentile {quantile(0.9)} | 99th percentile {quantile(0.99)} | below zero {sum(delay < 0 for delay in delays)}")
for limit in (90, 120, 180, 365):
    print(f"F1 | filed within {limit} days of the fiscal year end | {sum(0 <= delay <= limit for delay in delays)} of {with_day} | {100 * sum(0 <= delay <= limit for delay in delays) / with_day:.1f} percent")

for company in filed_years:
    filed_years[company].sort()
ages: Counter = Counter()
months = companies = 0
seen: set[str] = set()
with gzip.open(PRICES, "rt", encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] != "training" or not "2010-01" <= row["month"] <= "2025-12":
            continue
        months += 1
        seen.add(row["company_number"])
        year, month = int(row["month"][:4]), int(row["month"][5:7])
        month_end = f"{year:04d}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}"
        filed = filed_years.get(row["company_number"], [])
        position = bisect.bisect_right(filed, (month_end, "9999"))
        if position == 0:
            ages["no fiscal year whose report was filed by the end of the month"] += 1
            continue
        newest_end = max(end for _day, end in filed[:position])
        age = (year - int(newest_end[:4])) * 12 + month - int(newest_end[5:7])
        ages["up to 12 months" if age <= 12 else "13 to 18 months" if age <= 18 else "19 to 24 months" if age <= 24 else "more than 24 months"] += 1
print(f"F2 | training-side company-months of the price table from 2010-01 to 2025-12 | {months} | of companies | {len(seen)}")
for label in ("up to 12 months", "13 to 18 months", "19 to 24 months", "more than 24 months", "no fiscal year whose report was filed by the end of the month"):
    print(f"F2 | age of the newest filed fiscal year at the end of the month | {label} | {ages[label]} | {100 * ages[label] / months:.1f} percent")
sys.exit(0)
