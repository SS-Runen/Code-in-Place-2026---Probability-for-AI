#!/usr/bin/env python3
"""How often the kinds of non-material change (cell 39 of the student's notebook; `Measures catalogue.md`, section 6) touch the data in force. Training side only. Labels and counts only;
reads, writes nothing.

Written by the AI (Claude Opus 5.5) on 2026-12-02 for the student's question of 12:49:12 (decision record, entry 517): "What changes are required to account for all non-material changes to
the values of measures or data values?" The training side only (the student's rule of entry 144). Printed:
  N1  reporting currency: training rows by currency; companies whose rows stand in more than one currency;
  N2  exchange rates (the BIS's monthly averages in the economy table): for the currencies of most training rows, the yearly average of 2010 and 2025 (or the latest year) and the
      lowest and highest yearly average of 2010 to 2025, in units of the currency for one U.S. dollar;
  N3  consumer prices of the United States (the BIS's index in the economy table): the yearly average of 2025 (or the latest year) against 2010;
  N4  the lease rule of 2019 (operating leases on the balance sheet): companies whose operating lease liability first stands in a fiscal year ending from 2019-01-01 to 2020-06-30, with a row
      of the fiscal year before; the median of total liabilities of that year over the year before, for them and for the companies of the same years without an operating lease liability;
  N5  accounting standards: training companies whose item values come from both the U.S. taxonomy (us-gaap) and the international one (ifrs-full);
  N6  the revenue rule of 2018: companies whose revenue (item C11) stands under one tag in fiscal years ending in 2016 or 2017 and under another in 2019 or 2020;
  N7  profit: companies whose method of net income (C01_method) changes between rows;
  N8  fiscal years: companies whose fiscal year ends in more than one month of the year; rows whose period (period_start to fiscal_year_end) lasts under 330 or over 400 days;
  N9  share splits: training companies with prices that have a month with a split factor other than 1; companies whose balance-sheet share count (C10) changes by a factor of 1.9 or more
      from one fiscal year to the next.
`--plant-error`: one company more is counted in N1 as having rows in more than one currency.
"""
from __future__ import annotations

import csv
import gzip
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

VARIANT = Path(__file__).resolve().parents[2]
TABLES = VARIANT / "Processed data" / "Tables of measures"


def number(text: str) -> float | None:
    try:
        return float(text) if text.strip() else None
    except ValueError:
        return None


def main(arguments: list[str]) -> int:
    rows_of = defaultdict(list)
    currency_rows = Counter()
    with open(TABLES / "company measures by fiscal year.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["side"] != "training":
                continue
            currency_rows[row["currency"] or "(none)"] += 1
            rows_of[row["company_number"]].append({"end": row["fiscal_year_end"], "start": row["period_start"], "currency": row["currency"], "method": row["C01_method"],
                                                   "lease": number(row["C09_operating_lease_liability"]), "liabilities": number(row["H03_total_liabilities"]),
                                                   "shares": number(row["C10_shares_balance_sheet"])})
    for company in rows_of:
        rows_of[company].sort(key=lambda item: item["end"])
    several = [company for company, rows in rows_of.items() if len({item["currency"] for item in rows if item["currency"]}) > 1]
    extra = 1 if "--plant-error" in arguments else 0
    print(f"N1 | training rows {sum(currency_rows.values())} | rows not in USD {sum(value for key, value in currency_rows.items() if key != 'USD')} | by currency | "
          + " | ".join(f"{key} {value}" for key, value in currency_rows.most_common(8)))
    print(f"N1 | training companies {len(rows_of)} | with rows in more than one currency {len(several) + extra}")

    rates = defaultdict(lambda: defaultdict(list))
    prices_us = defaultdict(list)
    with open(TABLES / "economy measures.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["measure"] != "S" or row["source"] != "BIS":
                continue
            value = number(row["value"])
            if value is None:
                continue
            series = row["series"]
            if series.endswith(" A") and len(series.split()) == 3:
                rates[(row["economy"], series.split()[1])][row["period"][:4]].append(value)
            if row["economy"] == "US" and series == "US 628":
                prices_us[row["period"][:4]].append(value)
    for currency, _count in currency_rows.most_common(9):
        if currency in ("USD", "(none)", ""):
            continue
        keys = [key for key in rates if key[1] == currency]
        if not keys:
            print(f"N2 | {currency} | no exchange rate in the economy table")
            continue
        key = max(keys, key=lambda item: len(rates[item]))
        yearly = {year: statistics.fmean(values) for year, values in rates[key].items() if "2010" <= year <= "2025"}
        last = max(yearly)
        print(f"N2 | {currency} | series of {key[0]} | 2010 {yearly.get('2010', float('nan')):.4f} | {last} {yearly[last]:.4f} | lowest yearly {min(yearly.values()):.4f} | highest yearly {max(yearly.values()):.4f} | highest over lowest {max(yearly.values()) / min(yearly.values()):.3f}")
    if prices_us:
        years = sorted(year for year in prices_us if "2010" <= year <= "2025")
        first, last = years[0], years[-1]
        print(f"N3 | U.S. consumer prices (BIS index) | {first} {statistics.fmean(prices_us[first]):.2f} | {last} {statistics.fmean(prices_us[last]):.2f} | ratio {statistics.fmean(prices_us[last]) / statistics.fmean(prices_us[first]):.3f}")

    adopters, others = [], []
    for company, rows in rows_of.items():
        for before, now in zip(rows, rows[1:]):
            if not ("2019-01-01" <= now["end"] <= "2020-06-30"):
                continue
            if before["liabilities"] in (None, 0) or now["liabilities"] is None:
                continue
            ratio = now["liabilities"] / before["liabilities"]
            if now["lease"] and not before["lease"] and all(not item["lease"] for item in rows if item["end"] < now["end"]):
                adopters.append(ratio)
            elif not now["lease"] and not before["lease"]:
                others.append(ratio)
    print(f"N4 | companies whose operating lease liability first stands in a fiscal year ending 2019-01-01 to 2020-06-30, with a row the year before | {len(adopters)} | median of total liabilities over the year before {statistics.median(adopters):.3f}")
    print(f"N4 | companies of the same years without an operating lease liability in either year | {len(others)} | median of total liabilities over the year before {statistics.median(others):.3f}")

    taxonomies = defaultdict(set)
    revenue_tags = defaultdict(lambda: defaultdict(set))
    with gzip.open(VARIANT / "Processed data" / "Company item values" / "item values by company and fiscal year.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["company_number"] not in rows_of:
                continue
            if row["taxonomy"] in ("us-gaap", "ifrs-full"):
                taxonomies[row["company_number"]].add(row["taxonomy"])
            if row["item"] == "C11" and row["tag"]:
                year = row["fiscal_year_end"][:4]
                if year in ("2016", "2017"):
                    revenue_tags[row["company_number"]]["before"].add(row["tag"])
                elif year in ("2019", "2020"):
                    revenue_tags[row["company_number"]]["after"].add(row["tag"])
    print(f"N5 | training companies with item values under both us-gaap and ifrs-full | {sum(1 for value in taxonomies.values() if len(value) == 2)} | under ifrs-full only | {sum(1 for value in taxonomies.values() if value == {'ifrs-full'})}")
    both_periods = {company: tags for company, tags in revenue_tags.items() if tags["before"] and tags["after"]}
    switched = sum(1 for tags in both_periods.values() if not (tags["before"] & tags["after"]))
    print(f"N6 | companies with revenue in 2016 or 2017 and in 2019 or 2020 | {len(both_periods)} | whose tag of the later years is none of the earlier | {switched}")

    method_changes = sum(1 for rows in rows_of.values() if len({item["method"] for item in rows if item["method"]}) > 1)
    print(f"N7 | companies whose method of net income changes between rows | {method_changes} | of {len(rows_of)}")
    month_changes = sum(1 for rows in rows_of.values() if len({item["end"][5:7] for item in rows}) > 1)
    short = long = with_start = 0
    for rows in rows_of.values():
        for item in rows:
            if not item["start"]:
                continue
            with_start += 1
            days = (date.fromisoformat(item["end"]) - date.fromisoformat(item["start"])).days + 1
            short += days < 330
            long += days > 400
    print(f"N8 | companies whose fiscal year ends in more than one month of the year | {month_changes} | rows with a period start {with_start} | under 330 days {short} | over 400 days {long}")

    split_companies, split_months = set(), 0
    with gzip.open(TABLES / "month-end prices and price changes.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["side"] == "training":
                factor = number(row["split_factor"])
                if factor is not None and factor != 1:
                    split_companies.add(row["company_number"])
                    split_months += 1
    jumps = Counter()
    for company, rows in rows_of.items():
        for before, now in zip(rows, rows[1:]):
            if before["shares"] and now["shares"] and before["shares"] > 0 and now["shares"] > 0:
                ratio = now["shares"] / before["shares"]
                if ratio >= 1.9 or ratio <= 1 / 1.9:
                    jumps["rows"] += 1
                    jumps[company] = 1
    print(f"N9 | training companies with prices and a month with a split factor other than 1 | {len(split_companies)} | such months {split_months}")
    print(f"N9 | training companies whose balance-sheet share count changes by a factor of 1.9 or more between two fiscal years | {sum(1 for key in jumps if key != 'rows')} | such pairs of years {jumps['rows']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
