#!/usr/bin/env python3
"""How many months after a period its first value was published, measured from the OECD's dated editions on disk.

Written by the AI (Claude Fable 5.2) on 2026-12-02 after the student's answer "Latest known by then" (decision record, entry 537), as evidence for the publication delays that the rule needs.
It reads the 384 files `Data downloads/DBnomics/series values OECD publication-date editions of <year> ... page <n> (2026-11-27).json` (the OECD's data set of revisions of short-term statistics, as
DBnomics holds it: each series as each monthly edition published it, editions of 2010-01 to 2025-12) and writes nothing. The files hold no company, so they belong to neither side of the master split.

What is measured. For each measure (GDP volume by the quarter, household consumption volume by the quarter, consumer prices), each area and each period: the FIRST edition on disk that holds a value for
the period. The delay is the number of months from the month in which the period ends to the month of that edition (a quarter that ends in March and first stands in the edition of June: 3 months).
Only a period that is ABSENT from at least one earlier edition on disk of the same measure and area is counted: a period that already stands in the first edition on disk was published before, and its
first edition is not on disk. And only a period that ENDS in or after the month of the first edition on disk of its series is counted: an older period that first appears in a later edition is history
added afterwards (a series lengthened backwards), not a new period, and its "delay" of many years would say nothing about how fast a new period is published; E4 counts those left out. An edition is a monthly snapshot, so the delay is known to the month, not to the day, and a value published late in a month may stand only in the next edition.
E1  for each measure and rhythm of the periods: the periods counted, and the delays in months (smallest, lower quartile, median, upper quartile, 90th percentile, largest).
E2  for each measure and rhythm: the share of counted periods whose delay is at most 1, 2, 3, 4, 6 and 9 months.
E3  for each measure and rhythm: the areas, and the smallest and the largest of the areas' median delays, with the areas that have them.
Output: labels and data only.
Bounds: one file is read at a time (a file above MAX_JSON_BYTES of `General tools/economy_files.py` is refused there); what is kept is, for each measure, area and period, the first edition and the editions seen.
"""
import importlib.util
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
FOLDER = PROJECT / "Data downloads" / "DBnomics"
PATTERN = "series values OECD publication-date editions of *.json"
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


first_edition: dict[tuple, int] = {}                     # (measure, area, rhythm, period) -> the first edition (as a count of months) that holds a value
editions_seen: dict[tuple, set[int]] = defaultdict(set)   # (measure, area, rhythm) -> the editions on disk that hold a series of it
files = 0
for path in sorted(FOLDER.glob(PATTERN)):
    files += 1
    for series in reader.dbnomics_series(path):
        dimensions = series["dimensions"]
        edition, measure, area = dimensions.get("EDITION", ""), dimensions.get("MEASURE", ""), dimensions.get("REF_AREA", "")
        if not re.fullmatch(r"\d{6}", edition):
            continue
        edition_month = int(edition[:4]) * 12 + int(edition[4:])
        for period in series["values"]:
            found = end_month(period)
            if found is None:
                continue
            rhythm, month = found
            editions_seen[(measure, area, rhythm)].add(edition_month)
            key = (measure, area, rhythm, period)
            if key not in first_edition or edition_month < first_edition[key]:
                first_edition[key] = edition_month

delays: dict[tuple, list[int]] = defaultdict(list)                    # (measure, rhythm) -> delays in months
added_afterwards: dict[tuple, int] = defaultdict(int)                 # (measure, rhythm) -> older periods that first appear in a later edition
by_area: dict[tuple, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
for (measure, area, rhythm, period), edition_month in first_edition.items():
    earlier = [edition for edition in editions_seen[(measure, area, rhythm)] if edition < edition_month]
    if not earlier:
        continue   # the period stands in the first edition on disk of its series: published before, not counted
    if end_month(period)[1] < min(editions_seen[(measure, area, rhythm)]):
        added_afterwards[(measure, rhythm)] += 1   # history added afterwards: not a new period
        continue
    delay = edition_month - end_month(period)[1]
    delays[(measure, rhythm)].append(delay)
    by_area[(measure, rhythm)][area].append(delay)

print(f"files read | {files} | measure, area, rhythm and period with a first edition | {len(first_edition)}")
for key in sorted(delays):
    found = sorted(delays[key])
    quartiles = statistics.quantiles(found, n=4)
    label = f"{key[0]} | periods by the {key[1]}"
    print(f"E1 | {label} | periods counted {len(found)} | delay in months: smallest {found[0]}, lower quartile {quartiles[0]:.0f}, median {statistics.median(found):.0f}, upper quartile {quartiles[2]:.0f}, "
          f"90th percentile {found[int(0.9 * len(found))]}, 99th percentile {found[int(0.99 * len(found))]}, largest {found[-1]}")
    print(f"E4 | {label} | older periods that first appear in a later edition, left out | {added_afterwards[key]}")
    print(f"E2 | {label} | share of the counted periods with a delay of at most: " + ", ".join(f"{limit} months {100 * sum(delay <= limit for delay in found) / len(found):.1f} percent" for limit in (1, 2, 3, 4, 6, 9)))
    medians = {area: statistics.median(values) for area, values in by_area[key].items() if len(values) >= 8}
    if medians:
        low, high = min(medians.values()), max(medians.values())
        print(f"E3 | {label} | areas with at least 8 counted periods {len(medians)} | smallest median delay of an area {low:.0f} months ({', '.join(sorted(a for a, m in medians.items() if m == low)[:8])}) | "
              f"largest {high:.0f} months ({', '.join(sorted(a for a, m in medians.items() if m == high)[:8])})")
sys.exit(0)
