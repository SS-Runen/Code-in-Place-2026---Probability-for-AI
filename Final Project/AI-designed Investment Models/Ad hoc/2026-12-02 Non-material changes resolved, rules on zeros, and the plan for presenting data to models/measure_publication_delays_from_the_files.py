#!/usr/bin/env python3
"""What the files on disk say about how long after a period its value is published, for each group of economy series.

Written by the AI (Claude Fable 5.2) on 2026-12-02 for the student's answer "Latest known by then" (decision record, entry 537): for a company's month, an economy value is that of the latest
period that had ended, and whose publication delay had passed, by the end of the month. The delays were not read at any source. This program measures what one download can show. It reads
`Processed data/Non-material changes/economy measures with their periods and changes.tsv` and writes nothing. The economy table holds no company, so it belongs to neither side of the master split.

What one download shows. A file was downloaded on one day (column fetched_on). For each series:
  AGE OF THE NEWEST VALUE   the days from the last day of the newest period with a value to the day of the download. That period was published by then, so its delay was AT MOST this many days.
  AGE OF THE NEXT PERIOD    the days from the last day of the period after it to the day of the download, if that period had ended by then. It had ended and the file holds no value for it, so its
                            delay was MORE THAN this many days (or the series has stopped).
A series whose newest value is older than STALE_PERIODS periods of its frequency is counted as stopped and left out of the summary of its group, because its age measures the stop, not a delay.
D1  for each group (measure, source, frequency): the series, the stopped series, and over the others the median, the lower quartile, the upper quartile and the largest age of the newest value, and
    the median age of the next period where one had ended; all in days.
D2  the same ages in whole months (a month counted as 30.44 days, rounded up), which is the form in which a delay would be set.
Output: labels and data only.
"""
import csv
import datetime as dt
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
TABLE = PROJECT / "Processed data" / "Non-material changes" / "economy measures with their periods and changes.tsv"
PERIOD_DAYS = {"month": 31, "quarter": 92, "year": 366}
STALE_PERIODS = 3          # a newest value older than this many periods of its frequency: the series counts as stopped
MAX_ROWS = 5_000_000


def next_last_day(last_day: str, frequency: str) -> str:
    """The last day of the period after a period that ends on last_day: one month, three months or twelve months later, at the end of that month. Pure."""
    date = dt.date.fromisoformat(last_day)
    months = {"month": 1, "quarter": 3, "year": 12}[frequency]
    index = date.year * 12 + date.month - 1 + months
    year, month = index // 12, index % 12 + 1
    first_of_following = dt.date(year + (month == 12), month % 12 + 1, 1)
    return (first_of_following - dt.timedelta(days=1)).isoformat()


def days(earlier: str, later: str) -> int:
    return (dt.date.fromisoformat(later) - dt.date.fromisoformat(earlier)).days


newest: dict[tuple, tuple[str, str]] = {}   # series -> (last day of its newest period with a value, day of the download)
with open(TABLE, encoding="utf-8", newline="") as handle:
    for count, row in enumerate(csv.DictReader(handle, delimiter="\t"), start=1):
        if count > MAX_ROWS:
            raise ValueError("the table has more rows than MAX_ROWS")
        if row["value"] == "" or not row["period_last_day"] or not row["fetched_on"] or row["frequency"] not in PERIOD_DAYS:
            continue
        key = (row["measure"], row["source"], row["frequency"], row["economy"], row["series"])
        if key not in newest or row["period_last_day"] > newest[key][0]:
            newest[key] = (row["period_last_day"], row["fetched_on"])

groups: dict[tuple, list[tuple[int, int | None]]] = defaultdict(list)
stopped: dict[tuple, int] = defaultdict(int)
for (measure, source, frequency, _economy, _series), (last_day, fetched) in newest.items():
    age = days(last_day, fetched)
    if age > STALE_PERIODS * PERIOD_DAYS[frequency]:
        stopped[(measure, source, frequency)] += 1
        continue
    following = next_last_day(last_day, frequency)
    groups[(measure, source, frequency)].append((age, days(following, fetched) if following < fetched else None))

months = lambda number: math.ceil(number / 30.44)
print(f"series with a value, a period and a day of download | {len(newest)}")
for key in sorted(set(groups) | set(stopped)):
    found = groups.get(key, [])
    label = " | ".join(key)
    if not found:
        print(f"D1 | {label} | series {stopped[key]} | all count as stopped")
        continue
    ages = sorted(age for age, _next in found)
    nexts = sorted(following for _age, following in found if following is not None)
    quartiles = statistics.quantiles(ages, n=4) if len(ages) >= 4 else [ages[0], statistics.median(ages), ages[-1]]
    print(f"D1 | {label} | series {len(found) + stopped[key]} | stopped {stopped[key]} | age of the newest value in days: lower quartile {quartiles[0]:.0f}, median {statistics.median(ages):.0f}, upper quartile {quartiles[2]:.0f}, largest {ages[-1]}"
          f" | series whose next period had ended {len(nexts)}" + (f", median age of that next period {statistics.median(nexts):.0f} days" if nexts else ""))
    print(f"D2 | {label} | in whole months: the newest value was at most {months(statistics.median(ages))} months old in the median series, {months(ages[-1])} in the oldest"
          + (f"; the next period, not yet in the file, had ended {months(statistics.median(nexts))} months before in the median series" if nexts else "; no next period had ended"))
sys.exit(0)
