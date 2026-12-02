#!/usr/bin/env python3
"""What the groups of economy series without a release calendar or a measured delay hold, and what one download says about when their values came out.

Written by the AI (Claude Fable 5.2) on 2026-12-02 for the student's message of 19:36:10 that day (decision record, entry 550): "What missing information do you need? ... What is missing their and what
needs to be decided?" It reads `Processed data/Non-material changes/economy measures with their periods and changes.tsv`, the company table and the price table, and writes nothing.
TRAINING SIDE ONLY for every count of companies and company-months (the student's rule of entry 144). The economy table holds no company, so it belongs to neither side of the master split.

A group of series is a measure, a source and a rhythm. BASIS below says, for each of the 28 groups of the table, where a publication delay can come from. It is the AI's classification of 2026-12-02
(section 8.4 of the AI's list of open questions in this folder): "calendar" (a page kept in `Pages kept as extracted text/` gives it), "editions" (the OECD's dated editions on disk measure it),
"assumed" (the AI only assumes that the series comes out with another one), "none". A group that the table holds and BASIS does not name stops the program.

What one download can say about a series (all in whole months, counted from the month in which a period ends):
  UPPER BOUND   the newest period with a value in the file had come out by the day of the download. Its delay was AT MOST the months from its end to the month of the download.
  LOWER HINT    the period after it had ended by the day of the download and the file holds no value for it. If the file was up to date, its delay is MORE THAN the months from its end to the
                month of the download. A copy that a go-between holds (the sources named "as DBnomics holds it") may simply be old, so for those this is no bound on the source.
  STALE         the newest value is older than three periods of the rhythm: the copy stopped, and the day of the download says nothing about a delay.
H1  for each group without a basis: its series and economies; the stale series; over the others, the upper bound (smallest, middle and largest series) and, where the next period had ended,
    the lower hint (middle series); and the month in which the group's newest period ends.
H2  for each of the measures E02, E04 and E05: the economies that have a series only in groups without a basis, and the economies that also have one in a group with a calendar or with editions;
    and the training-side company-months of the price table from 2010-01 to 2025-12 whose company has its home in an economy of each kind.
H3  the 28 groups by their basis: groups and series.
H4  the group E05 of the OECD, whose basis is "editions": its series and economies, and which of its economies are among the areas for which the edition files hold GDP volume. The list of
    those areas is copied from line V4 of the output of 18.18 of `check_what_the_oecd_editions_on_disk_cover.py` in this folder, with the project's two-letter codes.
H5  for each home economy of a training-side company with a price whose only series of E05 is the IMF's: the upper bound of its freshest series, or that all its series are stale.
    (H4 and H5 were added to the first form of this program, whose output of 19.40 is kept beside it.)
Output: labels and data only.
Bounds: the economy table is read row by row (refused above MAX_ROWS); kept are the newest period of each series and the economies of each group. The company and price tables are read row by row.
"""
import csv
import gzip
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
TABLE = PROJECT / "Processed data" / "Non-material changes" / "economy measures with their periods and changes.tsv"
COMPANY_TABLE = PROJECT / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
PRICES = PROJECT / "Processed data" / "Tables of measures" / "month-end prices and price changes.tsv.gz"
MAX_ROWS = 5_000_000
PERIOD_DAYS = {"month": 31, "quarter": 92, "year": 366}
STEP_MONTHS = {"month": 1, "quarter": 3, "year": 12}
STALE_PERIODS = 3
DBNOMICS, QSA = "as DBnomics holds it", "OECD quarterly sector accounts, as DBnomics holds them"
BASIS = {
    ("E01", "BIS", "quarter"): "calendar", ("E01", "IMF", "year"): "calendar", ("E02", "BIS", "quarter"): "calendar", ("E02", "IMF", "year"): "none", ("E02", "World Bank", "year"): "calendar",
    ("E03", "BEA", "month"): "calendar", ("E04", f"Eurostat, {DBNOMICS}", "quarter"): "calendar", ("E04", f"NBS of China, {DBNOMICS}", "quarter"): "calendar", ("E04", QSA, "quarter"): "none",
    ("E04", f"OECD, {DBNOMICS}", "quarter"): "calendar", ("E04", f"OECD, {DBNOMICS}", "year"): "none", ("E05", "BEA", "quarter"): "calendar", ("E05", "BEA, computed here", "quarter"): "calendar",
    ("E05", "IMF", "quarter"): "none", ("E05", f"IMF, {DBNOMICS}", "quarter"): "none", ("E05", f"OECD, {DBNOMICS}", "quarter"): "editions", ("E06", "BEA", "month"): "calendar",
    ("E07", "BEA, computed here", "quarter"): "calendar", ("E07", "BLS and BEA, computed here", "quarter"): "calendar", ("E07", f"BLS, {DBNOMICS}", "quarter"): "calendar", ("S", "BIS", "month"): "calendar",
    ("S", "IMF", "month"): "none", ("S", "IMF", "quarter"): "none", ("S", "IMF", "year"): "none", ("S", f"IMF, {DBNOMICS}", "quarter"): "none", ("S", f"OECD, {DBNOMICS}", "quarter"): "assumed",
    ("S", f"OECD, {DBNOMICS}", "year"): "none", ("S", "World Bank, quarterly public sector debt", "quarter"): "none",
}


def month_count(day: str) -> int:
    """The count of months of an ISO day: year * 12 + month. Pure."""
    return int(day[:4]) * 12 + int(day[5:7])


def days_between(earlier: str, later: str) -> int:
    import datetime as dt
    return (dt.date.fromisoformat(later) - dt.date.fromisoformat(earlier)).days


newest: dict[tuple, tuple[str, str]] = {}            # (group, economy, series) -> (last day of the newest period with a value, day of the download)
economies: dict[tuple, set[str]] = defaultdict(set)   # group -> economies with a value
with open(TABLE, encoding="utf-8", newline="") as handle:
    for count, row in enumerate(csv.DictReader(handle, delimiter="\t"), start=1):
        if count > MAX_ROWS:
            raise ValueError("the table has more rows than MAX_ROWS")
        if row["value"] == "" or not row["period_last_day"] or not row["fetched_on"]:
            continue
        group = (row["measure"], row["source"], row["frequency"])
        if group not in BASIS:
            raise ValueError(f"a group of the table that BASIS does not name: {group}")
        economies[group].add(row["economy"])
        key = (group, row["economy"], row["series"])
        if key not in newest or row["period_last_day"] > newest[key][0]:
            newest[key] = (row["period_last_day"], row["fetched_on"])

series_of: dict[tuple, list[tuple[str, str]]] = defaultdict(list)
for (group, _economy, _series), found in newest.items():
    series_of[group].append(found)

for group in sorted(group for group, basis in BASIS.items() if basis == "none"):
    found = series_of.get(group, [])
    rhythm = group[2]
    live = [(last, fetched) for last, fetched in found if days_between(last, fetched) <= STALE_PERIODS * PERIOD_DAYS[rhythm]]
    upper = sorted(month_count(fetched) - month_count(last) for last, fetched in live)
    lower = sorted(month_count(fetched) - (month_count(last) + STEP_MONTHS[rhythm]) for last, fetched in live if month_count(last) + STEP_MONTHS[rhythm] < month_count(fetched))
    label = " | ".join(group)
    line = f"H1 | {label} | series {len(found)} | economies {len(economies[group])} | stale {len(found) - len(live)} | newest period of the group ends {max(last for last, _fetched in found)[:7]}"
    if upper:
        line += f" | upper bound in months, over the {len(upper)} series that are not stale: smallest {upper[0]}, middle {statistics.median(upper):g}, largest {upper[-1]}"
        line += (f" | lower hint in months, over the {len(lower)} of them whose next period had ended: middle {statistics.median(lower):g}" if lower else " | no next period had ended")
    else:
        line += " | every series is stale: the download says nothing"
    print(line)

home: dict[str, str] = {}
with open(COMPANY_TABLE, encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] == "training":
            home.setdefault(row["company_number"], row["home_economy"])
months_of_economy: Counter = Counter()
with gzip.open(PRICES, "rt", encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        if row["side"] == "training" and "2010-01" <= row["month"] <= "2025-12":
            months_of_economy[home.get(row["company_number"], "")] += 1
all_months = sum(months_of_economy.values())
for measure in ("E02", "E04", "E05"):
    with_basis = set().union(*(economies[group] for group, basis in BASIS.items() if group[0] == measure and basis in ("calendar", "editions")))
    without = set().union(*(economies[group] for group, basis in BASIS.items() if group[0] == measure and basis == "none"))
    only = sorted(without - with_basis)
    homes_only = sorted(economy for economy in only if months_of_economy.get(economy))
    homes_with = sorted(economy for economy in with_basis if months_of_economy.get(economy))
    homes_neither = sorted(economy for economy in months_of_economy if economy not in with_basis and economy not in without)
    print(f"H2 | {measure} | economies with a series in a group with a calendar or with editions {len(with_basis)} | economies with a series only in groups without a basis {len(only)}"
          f" | training-side company-months with a price from 2010-01 to 2025-12: {all_months}, of them in a home economy with a basis {sum(months_of_economy[economy] for economy in homes_with)} ({len(homes_with)} home economies)"
          f", in a home economy with a series only in groups without a basis {sum(months_of_economy[economy] for economy in homes_only)} ({len(homes_only)} home economies: {' '.join(homes_only)})"
          f", in a home economy without any series of the measure {sum(months_of_economy[economy] for economy in homes_neither)} ({len(homes_neither)} home economies: {' '.join(homes_neither)})")
by_basis: dict[str, list[int]] = defaultdict(list)
for group, basis in BASIS.items():
    by_basis[basis].append(len(series_of.get(group, [])))
for basis in ("calendar", "editions", "assumed", "none"):
    print(f"H3 | basis {basis} | groups {len(by_basis[basis])} | series {sum(by_basis[basis])}")
print(f"H3 | all groups {len(BASIS)} | all series {len(newest)}")

EDITION_AREAS_GDP = set("AU BE BR CA CH CL CO CZ DE DK XM ES FI FR GB GR HU ID IN IE IL IT JP KR LU MX NL NO NZ RU SE TR US ZA".split())   # 33 economies and the euro area (XM for EA18, EA19, EA20)
oecd = ("E05", f"OECD, {DBNOMICS}", "quarter")
inside = sorted(economies[oecd] & EDITION_AREAS_GDP)
outside = sorted(economies[oecd] - EDITION_AREAS_GDP)
print(f"H4 | {' | '.join(oecd)} | series {len(series_of[oecd])} | economies {len(economies[oecd])} | among the areas of the edition files for GDP volume {len(inside)} | not among them {len(outside)}: {' '.join(outside)}"
      f" | home economies of training-side companies with a price among those not in the files: {' '.join(economy for economy in outside if months_of_economy.get(economy)) or 'none'}")
imf = ("E05", "IMF", "quarter")
with_basis_e05 = set().union(*(economies[group] for group, basis in BASIS.items() if group[0] == "E05" and basis in ("calendar", "editions")))
bounds: dict[str, list[int]] = defaultdict(list)
for (group, economy, _series), (last, fetched) in newest.items():
    if group == imf and days_between(last, fetched) <= STALE_PERIODS * PERIOD_DAYS["quarter"]:
        bounds[economy].append(month_count(fetched) - month_count(last))
only_imf = sorted(economy for economy in economies[imf] - with_basis_e05 if months_of_economy.get(economy))
print("H5 | E05 | home economies whose only series is the IMF's, with the upper bound in months of the freshest series and the training-side company-months | "
      + ", ".join(f"{economy} {'stale' if economy not in bounds else min(bounds[economy])} ({months_of_economy[economy]})" for economy in only_imf))
sys.exit(0)
