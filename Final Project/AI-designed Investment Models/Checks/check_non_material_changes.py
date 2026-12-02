#!/usr/bin/env python3
"""Checks the tables of stage 16 (`Processed data/Non-material changes/`) against the tables and files they were built from. Written by the AI (Claude Fable 5.2) on 2026-12-02 (decision record, entries 533 and 534).

Without loading `General tools/resolve_non_material_changes.py`, `price_indexes.py` or `exchange_rates.py`, it works out anew, with its own reading of the BIS's files:
  K01  the adjusted company table has one row for each row of the company table, with the same company, fiscal year end and side, in the same order;
  K02  every row names the base year of `Non-material changes settings.tsv`;
  K03  total assets at the prices and the rate of the base year, for every row in a currency with a rate and an index: value / mean rate of the base year x mean index of the base year / index of the month;
  K04  the profit at the prices and the rate of the base year per 365 days, for every row with a period: the same over the months of the period, x 365 / days;
  K05  no adjusted level stands where the company table has no value (no value is made from nothing), for the levels that are copied from a column of the company table;
  K06  the lease arithmetic: total liabilities without lease liabilities = total liabilities less the liability taken out; before the rule the total as reported. And, since the student's order of
       entry 559 took the estimate of the lease liability out: every row has a state of its lease liability, a row marked as stated holds a lease liability in the company table or a liability taken
       out, a row before the rule without one is marked as absent, and the table has no column of an estimate;
  K07  the change of total assets from the year before inside one report, from the table of `comparatives_from_reports.py`: (this year - the year before) / |the year before|, where both stand under one tag;
  K08  the chain of share counts: the factor of a row is the ratio by which the next row's report restates it times the next row's factor, or 1 where the chain ends; an adjusted count = count x factor;
  K09  a state of the lease rule in every row, and no level without leases in a row whose state is not known;
  K10  the economy table with periods has one row for each row of the economy table, in its order, and its changes are those of the values a year before (a difference for a share of GDP or a rate, else a relative change);
  K11  an interpolated month of a price index is flagged in every row whose fiscal year end lies in it.
A value is compared after rounding as the tables are written; TOLERANCE allows for the last digit.
`--plant-error K03` (any id) makes the value worked out for that id wrong, to show that the check can fail. Output: one labelled line per id. Exit code 1 if a check fails.
Bounds: the two company tables are read side by side, one row of each at a time; the table of comparatives is read one row at a time and only total assets are kept (at most MAX_ROWS rows of a table).
"""
import calendar
import csv
import datetime as dt
import gzip
import io
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
TABLES = PROJECT / "Processed data" / "Tables of measures"
OUT = PROJECT / "Processed data" / "Non-material changes"
BIS = PROJECT / "Data downloads" / "BIS"
MAX_ROWS = 5_000_000
TOLERANCE = 0.011           # of money written with two decimals
SHARE_TOLERANCE = 0.0000011  # of a share written with six decimals
A = "_usd_at_the_prices_and_rate_of_the_base_year"
PREFERRED_AREA = {"EUR": "XM", "USD": "US", "AUD": "AU"}
COPIED_LEVELS = ("C02_total_assets", "C03_equity", "C04_cash_from_operations", "C05_share_pay", "C06_buybacks", "C07_capital_expenditure", "C11_revenue", "C12_physical_assets", "H03_total_liabilities",
                 "C17_current_liabilities", "C18_noncurrent_liabilities", "C01_net_income", "C13_free_cash_flow", "B_deposits", "C09_operating_lease_liability", "C09_future_minimum_operating_lease_payments")
results = []


def check(identifier: str, what: str, found, expected) -> None:
    if PLANT == identifier:
        found = ("planted error", found)
    results.append((identifier, what, found, expected))


def rows_of(path: Path, delimiter: str = "\t"):
    opener = (lambda: io.TextIOWrapper(gzip.open(path, "rb"), encoding="utf-8", newline="")) if path.name.endswith(".gz") else (lambda: open(path, encoding="utf-8", newline=""))
    with opener() as handle:
        for count, row in enumerate(csv.DictReader(handle, delimiter=delimiter), start=1):
            if count > MAX_ROWS:
                raise ValueError(f"{path.name} has more than MAX_ROWS rows")
            yield row


def newest(pattern: str) -> Path:
    return sorted(BIS.glob(pattern))[-1]


def settings() -> dict[str, str]:
    lines = [line.split("\t") for line in (PROJECT / "Non-material changes settings.tsv").read_text(encoding="utf-8").split("\n") if line.strip()]
    return {cells[0]: cells[1] for cells in lines[1:]}


SETTINGS = settings()
BASE = int(SETTINGS["base year"])
BASE_MONTHS = [f"{BASE:04d}-{month:02d}" for month in range(1, 13)]

# the BIS's files, read here anew: the index by area and month, the average rate by currency and month, and the area of each currency
index: dict[str, dict[str, float]] = {}
for row in rows_of(newest("consumer prices by the month index all areas (*).csv"), ","):
    if row["FREQ"] == "M" and row["UNIT_MEASURE"] == "628" and row["OBS_VALUE"] not in ("", "NaN"):
        index.setdefault(row["REF_AREA"], {})[row["TIME_PERIOD"]] = float(row["OBS_VALUE"])
interpolated: dict[str, set[str]] = {}
if SETTINGS["a single missing month of a price index"] == "interpolate":
    for area, series in index.items():
        for month in sorted(series):
            year, number = int(month[:4]), int(month[5:7])
            gap = f"{year + (number == 12):04d}-{number % 12 + 1:02d}"
            after = f"{int(gap[:4]) + (int(gap[5:7]) == 12):04d}-{int(gap[5:7]) % 12 + 1:02d}"
            if gap not in series and after in series:
                interpolated.setdefault(area, set()).add(gap)
        for gap in interpolated.get(area, ()):
            before = f"{int(gap[:4]) - (int(gap[5:7]) == 1):04d}-{(int(gap[5:7]) - 2) % 12 + 1:02d}"
            after = f"{int(gap[:4]) + (int(gap[5:7]) == 12):04d}-{int(gap[5:7]) % 12 + 1:02d}"
            series[gap] = (series[before] * series[after]) ** 0.5
rate: dict[str, dict[str, dict[str, float]]] = {}
for row in rows_of(newest("exchange rates by the month average all areas (*).csv"), ","):
    if row["OBS_VALUE"] not in ("", "NaN") and row["TIME_PERIOD"][:4] == str(BASE):
        rate.setdefault(row["CURRENCY"], {}).setdefault(row["REF_AREA"], {})[row["TIME_PERIOD"]] = float(row["OBS_VALUE"])
areas_of: dict[str, set[str]] = {}
for row in rows_of(newest("exchange rates by the month average all areas (*).csv"), ","):
    areas_of.setdefault(row["CURRENCY"], set()).add(row["REF_AREA"])


def area_of(currency: str) -> str | None:
    found = areas_of.get(currency, set())
    return PREFERRED_AREA[currency] if currency in PREFERRED_AREA and PREFERRED_AREA[currency] in found else next(iter(found)) if len(found) == 1 else None


def base_rate(currency: str) -> float | None:
    if currency == "USD":
        return 1.0
    area = area_of(currency)
    series = rate.get(currency, {}).get(area or "", {})
    return sum(series[month] for month in BASE_MONTHS) / 12 if all(month in series for month in BASE_MONTHS) else None


def base_index(series: dict[str, float]) -> float | None:
    return sum(series[month] for month in BASE_MONTHS) / 12 if all(month in series for month in BASE_MONTHS) else None


def months_of(first_day: str, last_day: str) -> list[tuple[str, int]]:
    first, last = dt.date.fromisoformat(first_day), dt.date.fromisoformat(last_day)
    months, year, month = [], first.year, first.month
    while (year, month) <= (last.year, last.month):
        start = first if (year, month) == (first.year, first.month) else dt.date(year, month, 1)
        end = last if (year, month) == (last.year, last.month) else dt.date(year, month, calendar.monthrange(year, month)[1])
        months.append((f"{year:04d}-{month:02d}", (end - start).days + 1))
        year, month = (year, month + 1) if month < 12 else (year + 1, 1)
    return months


def close(written: str, worked_out: float, tolerance: float) -> bool:
    return abs(float(written) - worked_out) <= tolerance + 1e-9 * abs(worked_out)


# total assets of the year before as each report states them (for K07): {(company, fiscal year end): (this year, the year before, same tag)}
assets_pairs: dict[tuple[str, str], tuple[str, str, str]] = {}
for row in rows_of(OUT / "values of each report for its own year and the year before.tsv.gz"):
    if row["item"] == "C02":
        assets_pairs[(row["company_number"], row["fiscal_year_end"])] = (row["value_in_the_report"], row["value_of_the_year_before_in_the_report"], row["same_tag"])

counts = {name: 0 for name in ("rows", "keys that differ", "another base year", "assets compared", "assets that differ", "assets missing here though a rate and an index exist", "profit compared", "profit that differs",
                               "levels from nothing", "lease rows compared", "lease rows that differ", "estimates compared", "estimates that differ", "changes compared", "changes that differ", "chain links compared",
                               "chain links that differ", "counts compared", "counts that differ", "rows without a state of the lease rule", "levels without leases in a row whose state is not known",
                               "rows at an interpolated month", "rows at an interpolated month without the flag")}
examples: dict[str, list] = {}


def differs(name: str, example) -> None:
    counts[name] += 1
    if len(examples.setdefault(name, [])) < 3:
        examples[name].append(example)


main_rows, adjusted_rows = rows_of(TABLES / "company measures by fiscal year.tsv"), rows_of(OUT / "company measures adjusted for non-material changes.tsv")
lease_items: dict[tuple[str, str], set[str]] = {}   # (company, fiscal year end) -> the lease items that the row's report holds, read here from the table of `comparatives_from_reports.py` (at most one set for each row of the company table)
with gzip.open(OUT / "lease items of each report.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
    for count, row in enumerate(csv.DictReader(handle, delimiter="\t"), start=1):
        if count > MAX_ROWS:
            raise ValueError("the table of lease items has more rows than MAX_ROWS")
        lease_items.setdefault((row["company_number"], row["fiscal_year_end"]), set()).add(row["item"])
previous = None   # (company, the adjusted row before)
ESTIMATE_COLUMNS: list[str] = []   # the columns of the adjusted table that would hold an estimate of the lease liability; none since the student's order of entry 559
pending_factor: tuple[str, str, float] | None = None
for main, adjusted in zip(main_rows, adjusted_rows):
    counts["rows"] += 1
    key = (main["company_number"], main["fiscal_year_end"])
    if key != (adjusted["company_number"], adjusted["fiscal_year_end"]) or main["side"] != adjusted["side"]:
        differs("keys that differ", key)
        continue
    counts["another base year"] += adjusted["base_year"] != str(BASE)
    if counts["rows"] == 1:
        ESTIMATE_COLUMNS = [column for column in adjusted if "estimate" in column or "lease_ratio" in column or "with_operating_leases" in column]
    currency, end, start = main["currency"], main["fiscal_year_end"], main["period_start"]
    area = area_of(currency) if currency else None
    series = index.get(area or "")
    rate_of_base = base_rate(currency) if currency else None
    level_of_base = base_index(series) if series else None
    # K03 total assets
    if main["C02_total_assets"] != "" and rate_of_base and level_of_base and end[:7] in series:
        worked_out = float(main["C02_total_assets"]) / rate_of_base * level_of_base / series[end[:7]]
        if adjusted["C02_total_assets" + A] == "":
            differs("assets missing here though a rate and an index exist", key)
        else:
            counts["assets compared"] += 1
            if not close(adjusted["C02_total_assets" + A], worked_out, TOLERANCE):
                differs("assets that differ", (key, adjusted["C02_total_assets" + A], round(worked_out, 2)))
    # K04 the profit, a flow of the row's period
    if main["C01_net_income"] != "" and start and rate_of_base and level_of_base and adjusted["C01_net_income" + A] != "":
        parts = months_of(start, end)
        days = sum(count for _month, count in parts)
        if all(month in series for month, _count in parts):
            worked_out = float(main["C01_net_income"]) / rate_of_base * sum(count / days * level_of_base / series[month] for month, count in parts) * 365 / days
            counts["profit compared"] += 1
            if not close(adjusted["C01_net_income" + A], worked_out, TOLERANCE):
                differs("profit that differs", (key, adjusted["C01_net_income" + A], round(worked_out, 2)))
    # K05 nothing from nothing
    for column in COPIED_LEVELS:
        if adjusted[column + A] != "" and main[column] == "":
            differs("levels from nothing", (key, column))
    # K06 the lease arithmetic
    state = adjusted["rule_leases_on_the_balance_sheet"]
    counts["rows without a state of the lease rule"] += state == ""
    if state.startswith("no report") and (adjusted["H03_total_liabilities_without_lease_liabilities"] != "" or adjusted["C02_total_assets_without_lease_assets"] != ""):
        differs("levels without leases in a row whose state is not known", key)
    if main["H03_total_liabilities"] != "" and adjusted["H03_total_liabilities_without_lease_liabilities"] != "":
        taken = float(adjusted["lease_liability_taken_out"]) if adjusted["lease_liability_taken_out"] != "" else 0.0
        if state.startswith("before") and adjusted["lease_liability_taken_out"] != "":
            differs("lease rows that differ", (key, "a liability taken out before the rule"))
        counts["lease rows compared"] += 1
        if not close(adjusted["H03_total_liabilities_without_lease_liabilities"], float(main["H03_total_liabilities"]) - taken, TOLERANCE):
            differs("lease rows that differ", (key, adjusted["H03_total_liabilities_without_lease_liabilities"], float(main["H03_total_liabilities"]) - taken))
    liability_state = adjusted.get("C09_operating_lease_liability_state", "")
    counts["estimates compared"] += 1
    items_held = lease_items.get(key, set())
    held = main["C09_operating_lease_liability"] != "" or main["C09_lease_liabilities_international"] != "" or any(
        name in items_held or {name + "_current", name + "_noncurrent"} <= items_held for name in ("L_operating_lease_liability", "L_lease_liabilities_international"))
    if liability_state == "" or (liability_state == "stated") != held or (not held and state.startswith("before") and not liability_state.startswith("absent")) \
            or (not held and not state.startswith("before") and not liability_state.startswith("unknown")):
        differs("estimates that differ", (key, state, liability_state, held))
    # K07 the change of total assets inside one report
    pair = assets_pairs.get(key)
    if pair and pair[1] != "" and pair[2] == "yes" and float(pair[1]) != 0:
        counts["changes compared"] += 1
        worked_out = (float(pair[0]) - float(pair[1])) / abs(float(pair[1]))
        written = adjusted["C02_total_assets_change_from_the_year_before_in_the_same_report"]
        if written == "" or not close(written, worked_out, SHARE_TOLERANCE):
            differs("changes that differ", (key, written, round(worked_out, 6)))
    # K08 the chain of share counts
    factor = adjusted["share_count_factor_to_that_basis"]
    if previous is not None and previous[0] == key[0] and previous[1]["share_count_factor_to_that_basis"] != "" and factor != "":
        counts["chain links compared"] += 1
        link = adjusted["share_count_restated_in_this_report_by"]
        expected = float(link) * float(factor) if link != "" else 1.0
        if abs(float(previous[1]["share_count_factor_to_that_basis"]) - expected) > 1e-5 * max(1.0, abs(expected)) + 1e-5 * abs(float(previous[1]["share_count_factor_to_that_basis"])):
            differs("chain links that differ", (previous[1]["fiscal_year_end"], key, previous[1]["share_count_factor_to_that_basis"], expected))
    if factor != "" and main["C10_shares_weighted_average_basic"] != "":
        counts["counts compared"] += 1
        worked_out = float(main["C10_shares_weighted_average_basic"]) * float(factor)
        if not close(adjusted["C10_shares_weighted_average_basic_on_the_basis_of_a_later_report"], worked_out, TOLERANCE + 1e-5 * abs(worked_out)):
            differs("counts that differ", (key, adjusted["C10_shares_weighted_average_basic_on_the_basis_of_a_later_report"], worked_out))
    # K11 an interpolated month
    if area in interpolated and end[:7] in interpolated[area]:
        counts["rows at an interpolated month"] += 1
        if end[:7] not in adjusted["price_index_months_interpolated"].split():
            differs("rows at an interpolated month without the flag", key)
    previous = (key[0], adjusted)
left_over = sum(1 for _row in main_rows) + sum(1 for _row in adjusted_rows)

check("K01", "one row for each row of the company table, with the same company, fiscal year end and side, in the same order (rows of one table without a row of the other; rows whose keys differ)", (left_over, counts["keys that differ"]), (0, 0))
check("K02", "every row names the base year of the settings", counts["another base year"], 0)
check("K03", f"total assets at the prices and the rate of {BASE}, worked out anew for {counts['assets compared']} rows (rows that differ; rows without a value here though a rate and an index exist)",
      (counts["assets that differ"], counts["assets missing here though a rate and an index exist"], counts["assets compared"] > 0), (0, 0, True))
check("K04", f"the profit at the prices and the rate of {BASE} per 365 days, worked out anew for {counts['profit compared']} rows (rows that differ)", (counts["profit that differs"], counts["profit compared"] > 0), (0, True))
check("K05", "no adjusted level where the company table has no value", counts["levels from nothing"], 0)
check("K06", f"the lease arithmetic of {counts['lease rows compared']} rows with total liabilities without leases, and the state of the lease liability of {counts['estimates compared']} rows (rows that differ; states that do not fit; columns of an estimate in the table)",
      (counts["lease rows that differ"], counts["estimates that differ"], counts["lease rows compared"] > 0, ESTIMATE_COLUMNS), (0, 0, True, []))
check("K07", f"the change of total assets inside one report, worked out anew for {counts['changes compared']} rows (rows that differ)", (counts["changes that differ"], counts["changes compared"] > 0), (0, True))
check("K08", f"the chain of share counts: {counts['chain links compared']} links and {counts['counts compared']} adjusted counts (those that differ)", (counts["chain links that differ"], counts["counts that differ"], counts["chain links compared"] > 0), (0, 0, True))
check("K09", "every row has a state of the lease rule, and no level without leases stands in a row whose state is not known", (counts["rows without a state of the lease rule"], counts["levels without leases in a row whose state is not known"]), (0, 0))

# K10 the economy table
economy_counts = {"rows": 0, "keys that differ": 0, "changes compared": 0, "changes that differ": 0}
series_values: dict[str, float] = {}
series_key = None
economy_main, economy_out = rows_of(TABLES / "economy measures.tsv"), rows_of(OUT / "economy measures with their periods and changes.tsv")
for main, out in zip(economy_main, economy_out):
    economy_counts["rows"] += 1
    key = (main["measure"], main["economy"], main["source"], main["series"], main["frequency"], main["what_it_is"], main["unit"])
    if (main["measure"], main["economy"], main["source"], main["series"], main["frequency"], main["period"], main["value"]) != (out["measure"], out["economy"], out["source"], out["series"], out["frequency"], out["period"], out["value"]):
        economy_counts["keys that differ"] += 1
        continue
    if key != series_key:
        series_key, series_values = key, {}
    series_values[main["period"]] = float(main["value"])
    earlier = series_values.get(f"{int(main['period'][:4]) - 1:04d}{main['period'][4:]}")
    if earlier is not None and out["change_from_a_year_before"] != "":
        economy_counts["changes compared"] += 1
        now = float(main["value"])
        worked_out = now - earlier if out["change_is"].startswith("a difference") else (now - earlier) / abs(earlier)
        if (main["unit"].lower() in ("percent of gdp", "percent", "percent a year")) != out["change_is"].startswith("a difference") or not close(out["change_from_a_year_before"], worked_out, SHARE_TOLERANCE):
            economy_counts["changes that differ"] += 1
            if len(examples.setdefault("economy changes that differ", [])) < 3:
                examples["economy changes that differ"].append((key[:5], main["period"], out["change_from_a_year_before"], worked_out))
economy_left_over = sum(1 for _row in economy_main) + sum(1 for _row in economy_out)
check("K10", f"the economy table with periods: one row for each of the {economy_counts['rows']} rows of the economy table in its order, and {economy_counts['changes compared']} changes worked out anew (rows left over; keys that differ; changes that differ)",
      (economy_left_over, economy_counts["keys that differ"], economy_counts["changes that differ"], economy_counts["changes compared"] > 0), (0, 0, 0, True))
check("K11", f"an interpolated month of a price index is flagged in every row whose fiscal year end lies in it ({counts['rows at an interpolated month']} such rows; those without the flag)", counts["rows at an interpolated month without the flag"], 0)

failed = 0
for identifier, what, found, expected in results:
    ok = found == expected
    failed += not ok
    print(f"{identifier} | {what} | {found} | {expected} | {'pass' if ok else 'FAIL'}")
for name, found in sorted(examples.items()):
    print(f"examples | {name} | {found}")
print(f"checks | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
