#!/usr/bin/env python3
"""What the OECD's dated editions on disk cover: a check of the AI's sentence "The OECD's dated editions on disk already show real delays for 2010 to 2025, counted over all their areas."

Written by the AI (Claude Fable 5.2) on 2026-12-02 after the student's message of 18:11:40 that day ("Measured delays may replace a calendar. I assume you were right in claiming that ..."), to check that
sentence against the files before the assumption is relied on. It reads the 384 files `Data downloads/DBnomics/series values OECD publication-date editions of <year> ... page <n> (2026-11-27).json`,
the World Bank's list of countries (for the two-letter code of each area), the company table and the price table, and writes nothing.
TRAINING SIDE ONLY for every count of companies and company-months (the student's rule of entry 144). The edition files hold no company, so they belong to neither side of the master split.

The delay of a period is counted as in `measure_publication_delays_from_the_oecd_editions.py` of this folder: the months from the month in which the period ends to the month of the first edition on
disk that holds a value for it; only a period that is absent from at least one earlier edition on disk of its measure and area, and that ends in or after the month of the first edition on disk of its
measure and area, is counted.

V1  the files: how many, the years of editions, whether every file was asked for the same list of areas, how many area codes that list has, and whether the pages of each year hold as many series as
    the interface said it had found for the year.
V2  the data set as the files describe it: its code, the number of measures and of editions in its own lists of labels (what exists at the source), the measures on disk, the first and the last
    edition in its list of labels, and the day the copy that was read had last been updated.
V3  for each measure and rhythm: the editions on disk (how many, the first, the last, the months between them without an edition).
V4  for each measure and rhythm: the area codes with a series, with at least one counted period, and with at least 8 counted periods.
V5  for each measure and rhythm: the counted periods by the year in which the period ends.
V6  for each measure and rhythm, over the areas with at least 8 counted periods: for each area the smallest delay that covers at least 95 percent of its counted periods, and how many areas have
    which such delay; the areas whose such delay is above 4 months are named. And the same with the largest delay of each area (a delay that covers every counted period of the area).
V7  the training-side company-months of the price table from 2010-01 to 2025-12, by whether the company's home economy has an area of its own in the edition files with at least 8 counted periods
    of the measure; and the home economies without one, with their company-months. The four codes of the euro area are aggregates: they count for the home economy that the company table writes
    as XM (the project's code of the euro area) and for no single member of the euro area. (The first form of this program, whose output of 18.15 is kept beside it, counted them for no home
    economy at all, so it listed XM among the home economies without an area.)
Output: labels and data only.
Bounds: one edition file is in memory at a time, and a file above MAX_JSON_BYTES of `General tools/economy_files.py` is refused; of each file only the keys of its series are kept (measure, area,
rhythm, period, first edition); the company table and the price table are read row by row.
"""
import csv
import gzip
import importlib.util
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
FOLDER = PROJECT / "Data downloads" / "DBnomics"
PATTERN = "series values OECD publication-date editions of *.json"
COUNTRIES = PROJECT / "Data downloads" / "World Bank" / "countries.json"
COMPANY_TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
PRICES = PROJECT / "Processed data" / "Tables of measures" / "month-end prices and price changes.tsv.gz"
ENOUGH_PERIODS = 8
SHARE_COVERED = 0.95
AGGREGATES = ("EA11", "EA18", "EA19", "EA20")
spec = importlib.util.spec_from_file_location("economy_files", PROJECT / "General tools" / "economy_files.py")
reader = importlib.util.module_from_spec(spec)
sys.modules["economy_files"] = reader
spec.loader.exec_module(reader)


def end_month(period: str) -> tuple[str, int] | None:
    """('quarter' or 'month', the count of months of the month in which the period ends) for '2010-Q1' or '2010-03'; None for any other text. Pure."""
    found = re.fullmatch(r"(\d{4})-Q([1-4])", period)
    if found:
        return "quarter", int(found.group(1)) * 12 + int(found.group(2)) * 3
    found = re.fullmatch(r"(\d{4})-(0[1-9]|1[0-2])", period)
    if found:
        return "month", int(found.group(1)) * 12 + int(found.group(2))
    return None


def month_text(count: int) -> str:
    """'2010-03' for the count of months 2010 * 12 + 3. Pure."""
    year, month = divmod(count - 1, 12)
    return f"{year:04d}-{month + 1:02d}"


def covering_delay(delays: list[int], share: float) -> int:
    """The smallest delay d such that at least `share` of the delays are at most d. Pure."""
    ordered = sorted(delays)
    for delay in ordered:
        if sum(other <= delay for other in ordered) >= share * len(ordered):
            return delay
    return ordered[-1]


# ---------------------------------------------------------------- the edition files
first_edition: dict[tuple, int] = {}                      # (measure, area, rhythm, period) -> the first edition (a count of months) that holds a value
editions_seen: dict[tuple, set[int]] = defaultdict(set)    # (measure, area, rhythm) -> the editions on disk with a series of it
editions_of_measure: dict[tuple, set[int]] = defaultdict(set)   # (measure, rhythm) -> editions on disk
area_lists: Counter = Counter()                            # the list of areas a file was asked for -> files
found_by_year: dict[str, set[int]] = defaultdict(set)      # year of editions -> the numbers of series that the interface said it had found
held_by_year: Counter = Counter()                          # year of editions -> series in the files of the year
about: dict[str, object] = {}
files = 0
for path in sorted(FOLDER.glob(PATTERN)):
    files += 1
    document = reader.read_json(path)
    year = re.search(r"editions of (\d{4}) ", path.name).group(1)
    asked = document.get("_meta", {}).get("args", {}).get("dimensions", {})
    area_lists[tuple(asked.get("REF_AREA", []))] += 1
    found_by_year[year].add(document.get("series", {}).get("num_found"))
    docs = document.get("series", {}).get("docs", [])
    held_by_year[year] += len(docs)
    if not about:
        dataset = document.get("dataset", {})
        labels = dataset.get("dimensions_values_labels", {})
        edition_labels = labels.get("EDITION", {}) if isinstance(labels.get("EDITION"), dict) else dict(labels.get("EDITION", []))
        measure_labels = labels.get("MEASURE", {}) if isinstance(labels.get("MEASURE"), dict) else dict(labels.get("MEASURE", []))
        area_labels = labels.get("REF_AREA", {}) if isinstance(labels.get("REF_AREA"), dict) else dict(labels.get("REF_AREA", []))
        about = {"code": dataset.get("code"), "updated": str(dataset.get("updated_at"))[:10], "measures": len(measure_labels), "editions": len(edition_labels),
                 "first edition": min(edition_labels) if edition_labels else "", "last edition": max(edition_labels) if edition_labels else "", "areas": len(area_labels)}
    for series in docs:
        dimensions = series.get("dimensions", {})
        edition, measure, area = dimensions.get("EDITION", ""), dimensions.get("MEASURE", ""), dimensions.get("REF_AREA", "")
        if not re.fullmatch(r"\d{6}", edition):
            continue
        edition_month = int(edition[:4]) * 12 + int(edition[4:])
        for period, value in zip(series.get("period", []), series.get("value", [])):
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                continue
            found = end_month(str(period))
            if found is None:
                continue
            rhythm = found[0]
            editions_seen[(measure, area, rhythm)].add(edition_month)
            editions_of_measure[(measure, rhythm)].add(edition_month)
            key = (measure, area, rhythm, str(period))
            if key not in first_edition or edition_month < first_edition[key]:
                first_edition[key] = edition_month
    del document

delays_of_area: dict[tuple, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))   # (measure, rhythm) -> area -> delays
by_year: dict[tuple, Counter] = defaultdict(Counter)                                       # (measure, rhythm) -> year in which the period ends -> counted periods
for (measure, area, rhythm, period), edition_month in first_edition.items():
    seen = editions_seen[(measure, area, rhythm)]
    ends = end_month(period)[1]
    if not any(edition < edition_month for edition in seen) or ends < min(seen):
        continue
    delays_of_area[(measure, rhythm)][area].append(edition_month - ends)
    by_year[(measure, rhythm)][(ends - 1) // 12] += 1

years = sorted(found_by_year)
print(f"V1 | files read | {files} | years of editions | {years[0]} to {years[-1]} ({len(years)} years)")
print(f"V1 | different lists of areas that the files were asked for | {len(area_lists)} | area codes in the list | {', '.join(str(len(areas)) for areas in area_lists)} | of them aggregates of the euro area | {sum(code in AGGREGATES for code in next(iter(area_lists)))}")
short = [year for year in years if len(found_by_year[year]) != 1 or held_by_year[year] != next(iter(found_by_year[year]))]
print(f"V1 | years whose files hold another number of series than the interface said it had found | {len(short)}" + (f" | {', '.join(short)}" if short else "")
      + f" | series held, smallest and largest year | {min(held_by_year.values())} and {max(held_by_year.values())}")
print(f"V2 | data set | {about['code']} | measures in its list of labels | {about['measures']} | on disk | {len({measure for measure, _rhythm in editions_of_measure})} ({', '.join(sorted({measure for measure, _rhythm in editions_of_measure}))})"
      f" | areas in its list of labels | {about['areas']} | editions in its list of labels | {about['editions']}, from {about['first edition']} to {about['last edition']} | the copy read was last updated on | {about['updated']}")
for key in sorted(editions_of_measure):
    editions = editions_of_measure[key]
    missing = [month_text(month) for month in range(min(editions), max(editions) + 1) if month not in editions]
    label = f"{key[0]} | periods by the {key[1]}"
    print(f"V3 | {label} | editions on disk {len(editions)} | first {month_text(min(editions))} | last {month_text(max(editions))} | months between them without an edition {len(missing)}" + (f" ({', '.join(missing[:12])})" if missing else ""))
    areas_with_series = sorted(area for (measure, area, rhythm) in editions_seen if (measure, rhythm) == key)
    counted = delays_of_area.get(key, {})
    enough = sorted(area for area, delays in counted.items() if len(delays) >= ENOUGH_PERIODS)
    print(f"V4 | {label} | area codes with a series {len(areas_with_series)} | with at least one counted period {len(counted)} | with at least {ENOUGH_PERIODS} counted periods {len(enough)} | with a series: {' '.join(areas_with_series)}")
    if counted:
        print(f"V5 | {label} | counted periods by the year in which the period ends | " + ", ".join(f"{year} {count}" for year, count in sorted(by_year[key].items())))
    if enough:
        covering = {area: covering_delay(counted[area], SHARE_COVERED) for area in enough}
        largest = {area: max(counted[area]) for area in enough}
        print(f"V6 | {label} | areas by the smallest delay in months that covers at least {SHARE_COVERED:.0%} of the area's counted periods | "
              + ", ".join(f"{delay} months: {count} areas" for delay, count in sorted(Counter(covering.values()).items()))
              + " | areas above 4 months: " + (", ".join(f"{area} {delay}" for area, delay in sorted(covering.items()) if delay > 4) or "none"))
        print(f"V6 | {label} | areas by the largest delay in months of the area's counted periods | "
              + ", ".join(f"{delay} months: {count} areas" for delay, count in sorted(Counter(largest.values()).items())))
        print(f"V6 | {label} | each area's median delay in months | " + ", ".join(f"{area} {statistics.median(counted[area]):g}" for area in enough))

# ---------------------------------------------------------------- the companies with a price (training side)
two_letters = {entry["iso3"]: code for code, entry in reader.world_bank_countries(COUNTRIES).items()}
home: dict[str, str] = {}
with open(COMPANY_TABLE, encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] == "training":
            home.setdefault(row["company_number"], row["home_economy"])
months_of_economy: Counter = Counter()
companies_of_economy: dict[str, set[str]] = defaultdict(set)
months = 0
with gzip.open(PRICES, "rt", encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] != "training" or not "2010-01" <= row["month"] <= "2025-12":
            continue
        months += 1
        economy = home.get(row["company_number"], "") or "(none)"
        months_of_economy[economy] += 1
        companies_of_economy[economy].add(row["company_number"])
print(f"V7 | training-side company-months of the price table from 2010-01 to 2025-12 | {months} | of companies | {sum(len(found) for found in companies_of_economy.values())} | in home economies | {len(months_of_economy)}")
for key in sorted(delays_of_area):
    enough = {"XM" if area in AGGREGATES else two_letters.get(area) for area, delays in delays_of_area[key].items() if len(delays) >= ENOUGH_PERIODS}
    inside = sum(count for economy, count in months_of_economy.items() if economy in enough)
    economies_inside = sum(1 for economy in months_of_economy if economy in enough)
    outside = sorted(((count, economy) for economy, count in months_of_economy.items() if economy not in enough), reverse=True)
    print(f"V7 | {key[0]} | periods by the {key[1]} | company-months whose home economy has an area of its own with at least {ENOUGH_PERIODS} counted periods | {inside} of {months} | {100 * inside / months:.1f} percent | "
          f"home economies with such an area {economies_inside} of {len(months_of_economy)} | United States alone {months_of_economy.get('US', 0)} ({100 * months_of_economy.get('US', 0) / months:.1f} percent) | "
          f"home economies without one, with their company-months: " + (", ".join(f"{economy} {count}" for count, economy in outside) or "none"))
sys.exit(0)
