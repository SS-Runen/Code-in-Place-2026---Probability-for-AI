#!/usr/bin/env python3
"""How many months after a period its value is released, counted from the release calendars that were kept as extracted text on 2026-12-02.

Written by the AI (Claude Fable 5.2) on 2026-12-02 for the student's order of entry 539 ("Read release calendars ...") and answer of entry 541 ("Keep extracted text"). It reads the files that
`General tools/keep_page_text.py` lists in `Pages kept as extracted text/List of pages kept.tsv` and writes nothing. The files hold no company, so they belong to neither side of the master split.

The delay of a release is counted in whole months: from the month in which the period ends to the month of the release day (a quarter that ends in March and is released on 18 September: 6 months).
This is the unit of the rule "latest known by then" (decision record, entry 537), which works on month ends: a value released in a month counts as known at the end of that month. The days from the
last day of the period to the release day are printed beside it. No margin is added here; the margin of one month that the student permits for periods shorter than a year (entry 543) is applied
where a delay is used, not where it is measured.
C1  BIS: for each of the six topics kept, the entries, how many lie on or before the day the page was kept (past) and after it (scheduled), and the delays.
C2  BEA: "Personal Income and Outlays" of each month, and the first estimate of GDP of each quarter (the row named Advance Estimate or Initial Estimate), in the schedules of 2025 and 2026.
C3  BLS: the usual weekly earnings of each quarter.
C4  IMF: for each year from 2010 to 2026, the month of the World Economic Outlook report of spring (the year's first report with a day in March or April) and of autumn (September or October), and
    the months from the December before it. Which of the two reports first holds an economy's value of the year before as an actual value is NOT in the page.
C5  World Bank: for each sentence that says that the national accounts or the GDP- and GNI-related data of a named year were released, the month of the update and the months from December of that year.
C6  OECD: the release days of 2026 for household income, GDP growth and inflation. The page of release days does not say which period a day is for; the three news releases of November 2026 that
    were kept name their period, and the other days are given the periods before it one after another. That step is this program's assumption and is printed as such.
C7  Eurostat: the first release of the sector accounts of households and businesses that the kept week holds.
C8  National Bureau of Statistics of China: the quarterly report on households' income of 2026; by note 2 of the calendar each release presents the quarter before.
Output: labels and data only.
Bounds: twelve small text files, each read whole through the list (the keeping tool refuses a text above 2,000,000 bytes).
"""
import calendar
import datetime as dt
import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
spec = importlib.util.spec_from_file_location("keep_page_text", PROJECT / "General tools" / "keep_page_text.py")
keeper = importlib.util.module_from_spec(spec)
sys.modules["keep_page_text"] = keeper
spec.loader.exec_module(keeper)

MONTHS = {name: number for number, name in enumerate(calendar.month_name) if name}
SHORT = {name[:3]: number for name, number in MONTHS.items()}
ORDINAL = {"1st": 1, "2nd": 2, "3rd": 3, "4th": 4, "First": 1, "Second": 2, "Third": 3, "Fourth": 4}
QUARTER_OF_WORD = {"first": 1, "second": 2, "third": 3, "fourth": 4}


def kept(source: str, title_begins: str) -> tuple[list[str], dt.date]:
    """The lines of the text of the one listed file of a source whose title begins so, and the day it was kept."""
    rows = [row for row in keeper.read_list(PROJECT) if row["source"] == source and row["title"].startswith(title_begins)]
    if len(rows) != 1:
        raise ValueError(f"expected one kept file of {source} whose title begins with {title_begins!r}, found {len(rows)}")
    text = keeper.text_of_a_kept_file((PROJECT / rows[0]["file"]).read_text(encoding="utf-8"))
    return text.rstrip("\n").split("\n"), dt.date.fromisoformat(rows[0]["kept_on"][:10])


def last_day(year: int, month: int) -> dt.date:
    return dt.date(year, month, calendar.monthrange(year, month)[1])


def delay(period_end: tuple[int, int], release: dt.date) -> tuple[int, int]:
    """(whole months from the month in which the period ends to the month of the release, days from the last day of the period to the release). Pure."""
    return (release.year - period_end[0]) * 12 + release.month - period_end[1], (release - last_day(*period_end)).days


def spread(delays: list[tuple[int, int]]) -> str:
    """'months: 6 in 15 releases | days: 156 to 171' for a list of (months, days). Pure."""
    months = Counter(months for months, _days in delays)
    return ("months: " + ", ".join(f"{value} in {count} releases" for value, count in sorted(months.items()))
            + f" | days: {min(days for _months, days in delays)} to {max(days for _months, days in delays)}")


# ---------------------------------------------------------------- C1 BIS
lines, kept_day = kept("BIS", "Release calendar of BIS statistics")
by_topic: dict[str, list] = {}
for line in lines[2:]:
    day, code, _name, _kind, period = line.split("\t")
    release = dt.date(*map(int, day.split("/")))
    end = (int(period[:4]), int(period[6]) * 3) if "-Q" in period else (int(period[:4]), int(period[5:7]))
    by_topic.setdefault(code, []).append((release, delay(end, release)))
print(f"C1 | BIS | the page was kept on {kept_day} | the page's sentence on its days: {lines[1].split('. ', 1)[1]}")
for code, found in by_topic.items():
    past = [value for release, value in found if release <= kept_day]
    coming = [value for release, value in found if release > kept_day]
    print(f"C1 | BIS | {code} | entries {len(found)} | past {len(past)} | scheduled {len(coming)} | past: {spread(past)} | scheduled: {spread(coming) if coming else 'none'}")

# ---------------------------------------------------------------- C2 BEA
income: list[tuple[str, dt.date, tuple[int, int]]] = []
first_estimates: list[tuple[str, dt.date, tuple[int, int]]] = []
notes: list[str] = []
for title in ("Release schedule of 2025", "Release schedule of 2026"):
    lines, _kept_day = kept("BEA", title)
    year = int(lines[1].split("\t")[0].removeprefix("Year "))
    for line in lines[2:]:
        when, _kind, release_text = line.split("\t")
        found = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}) ", when)
        if not found:
            notes.append(f"{year} | no release day in the row | {when} | {release_text}")
            continue
        release = dt.date(year, MONTHS[found.group(1)], int(found.group(2)))
        if release_text.startswith("Personal Income and Outlays, "):
            names = re.findall(r"(January|February|March|April|May|June|July|August|September|October|November|December)", release_text)
            period_year = int(re.search(r"(\d{4})$", release_text).group(1))
            for name in names:
                income.append((f"{name} {period_year}", release, delay((period_year, MONTHS[name]), release)))
        elif re.search(r"Advance Estimate|Initial Estimate", release_text):
            quarter = re.search(r"(1st|2nd|3rd|4th) Quarter(?: and Year)? (\d{4})", release_text)
            end = (int(quarter.group(2)), ORDINAL[quarter.group(1)] * 3)
            first_estimates.append((f"{quarter.group(1)} quarter of {quarter.group(2)}", release, delay(end, release)))
print(f"C2 | BEA | Personal Income and Outlays | months with a release day {len(income)} | {spread([value for _name, _release, value in income])}")
print("C2 | BEA | Personal Income and Outlays | months released more than 1 month after their end | " + (", ".join(f"{name} on {release} ({months} months, {days} days)" for name, release, (months, days) in income if months > 1) or "none"))
print(f"C2 | BEA | first estimate of GDP | quarters with a release day {len(first_estimates)} | {spread([value for _name, _release, value in first_estimates])}")
print("C2 | BEA | first estimate of GDP | quarters released more than 1 month after their end | " + (", ".join(f"{name} on {release} ({months} months, {days} days)" for name, release, (months, days) in first_estimates if months > 1) or "none"))
for note in notes:
    print(f"C2 | BEA | {note}")

# ---------------------------------------------------------------- C3 BLS
lines, kept_day = kept("BLS", "Schedule of releases for the usual weekly earnings")
found, past = [], 0
for line in lines[2:]:
    period, day, _hour = line.split("\t")
    word, _quarter, year = period.split(" ")
    match = re.fullmatch(r"([A-Z][a-z]{2})\. (\d{1,2}), (\d{4})", day)
    release = dt.date(int(match.group(3)), SHORT[match.group(1)], int(match.group(2)))
    found.append(delay((int(year), ORDINAL[word] * 3), release))
    past += release <= kept_day
# The first form of this line said "all of them scheduled, none past" as fixed words; one release of the schedule lay before the day the page was kept (output of 18.45).
print(f"C3 | BLS | usual weekly earnings by the quarter | releases in the schedule {len(found)} | past {past} | scheduled {len(found) - past} | {spread(found)}")

# ---------------------------------------------------------------- C4 IMF
lines, _kept_day = kept("IMF", "World Economic Outlook reports, the list of reports")
reports = []
for line in lines[1:]:
    day, _title, _address = line.split("\t")
    match = re.fullmatch(r"([A-Z][a-z]+) (\d{1,2}), (\d{4})", day)
    reports.append(dt.date(int(match.group(3)), MONTHS[match.group(1)], int(match.group(2))))
spring, autumn = {}, {}
for release in sorted(reports):
    if release.month in (3, 4):
        spring.setdefault(release.year, release)
    elif release.month in (9, 10):
        autumn.setdefault(release.year, release)
years = [year for year in range(2010, 2027)]
print(f"C4 | IMF | World Economic Outlook | years 2010 to 2026 with a report of spring {sum(year in spring for year in years)} of {len(years)} | month of its day on the page: "
      + ", ".join(f"{calendar.month_name[month]} in {count} years" for month, count in sorted(Counter(spring[year].month for year in years if year in spring).items()))
      + " | months from the December before: " + ", ".join(f"{value} in {count} years" for value, count in sorted(Counter(spring[year].month for year in years if year in spring).items())))
print(f"C4 | IMF | World Economic Outlook | years 2010 to 2026 with a report of autumn {sum(year in autumn for year in years)} of {len(years)} | month of its day on the page: "
      + ", ".join(f"{calendar.month_name[month]} in {count} years" for month, count in sorted(Counter(autumn[year].month for year in years if year in autumn).items()))
      + " | months from the December before: " + ", ".join(f"{value} in {count} years" for value, count in sorted(Counter(autumn[year].month for year in years if year in autumn).items())))
print("C4 | IMF | World Economic Outlook | days of the reports of spring | " + ", ".join(spring[year].isoformat() for year in years if year in spring))
print("C4 | IMF | World Economic Outlook | days of the reports of autumn | " + ", ".join(autumn[year].isoformat() for year in years if year in autumn))
lines, kept_day = kept("IMF", "Global Debt Database")
print(f"C4 | IMF | Global Debt Database | kept on {kept_day} | lines of the page that name years: " + " ; ".join(lines[1:3]) + f" | latest monitor named: {lines[-1]} | the page states no day of an update")

# ---------------------------------------------------------------- C5 World Bank
lines, _kept_day = kept("World Bank", "Data updates and errata")
found = []
for line in lines[1:]:
    update, sentence = line.split("\t")
    data_year = re.search(r"(?:[Tt]he |^)(\d{4}) data|data for (\d{4})", sentence)   # "The 2023 data ..." begins with a capital letter; the first form of this line missed it (output of 18.44)
    if not data_year or not re.search(r"national accounts|GDP- and GNI-related|GDP and GNI-related", sentence):
        continue
    year = int(data_year.group(1) or data_year.group(2))
    month_name, update_year = update.split(" ")
    found.append((year, MONTHS[month_name], int(update_year)))
print(f"C5 | World Bank | yearly national accounts in the World Development Indicators | years of data with a sentence {len(found)} ({min(year for year, _m, _y in found)} to {max(year for year, _m, _y in found)}) | "
      "month of the update: " + ", ".join(f"{calendar.month_name[month]} in {count} years" for month, count in sorted(Counter(month for _year, month, _update_year in found).items()))
      + " | months from December of the data's year: " + ", ".join(f"{value} in {count} years" for value, count in sorted(Counter((update_year - year) * 12 + month - 12 for year, month, update_year in found).items())))

# ---------------------------------------------------------------- C6 OECD
lines, _kept_day = kept("OECD", "Release dates for OECD statistics news releases")
sections: dict[str, list[dt.date]] = {}
for line in lines[4:]:
    section, days = line.split("\t")
    for day, month_name, year in re.findall(r"(\d{1,2}) ([A-Z][a-z]+) (\d{4})", days):
        sections.setdefault(section, []).append(dt.date(int(year), MONTHS[month_name], int(day)))
anchors, _kept_day = kept("OECD", "Insights page")
anchor_of = {}
for line in anchors[1:]:
    day_text, headline = line.split("\t")
    day, month_name, year = day_text.split(" ")
    release = dt.date(int(year), MONTHS[month_name], int(day))
    quarter = re.search(r"\b(?:Q([1-4])|(first|second|third|fourth) quarter of) ?(\d{4})", headline)
    month = re.search(r"in (January|February|March|April|May|June|July|August|September|October|November|December) (\d{4})$", headline)
    if quarter:
        number = int(quarter.group(1)) if quarter.group(1) else QUARTER_OF_WORD[quarter.group(2)]
        anchor_of[release] = ("quarter", (int(quarter.group(3)), number * 3), headline)
    elif month:
        anchor_of[release] = ("month", (int(month.group(2)), MONTHS[month.group(1)]), headline)
for section in ("Growth and economic well-being", "OECD GDP Growth", "Inflation (measured by the Consumer Price Index)"):
    days = sorted(day for day in sections[section] if day.year == 2026)
    anchor_day = next((day for day in days if day in anchor_of), None)
    if anchor_day is None:
        print(f"C6 | OECD | {section} | release days of 2026: {', '.join(day.isoformat() for day in days)} | no kept news release names the period of one of them")
        continue
    rhythm, end, headline = anchor_of[anchor_day]
    step = 3 if rhythm == "quarter" else 1
    stated = delay(end, anchor_day)
    assumed = []
    for index, day in enumerate(days):
        months_back = (days.index(anchor_day) - index) * step
        total = end[0] * 12 + end[1] - 1 - months_back
        assumed.append(delay((total // 12, total % 12 + 1), day))
    print(f"C6 | OECD | {section} | release days of 2026: {len(days)} | STATED by a kept news release: the release of {anchor_day} is for the {rhythm} that ends in {end[0]}-{end[1]:02d} ({stated[0]} months, {stated[1]} days)"
          f" | ASSUMED by this program (each other day is for the period one step before or after): {spread(assumed)}")

# ---------------------------------------------------------------- C7 Eurostat
lines, _kept_day = kept("Eurostat", "Release calendar")
for line in lines[2:]:
    day_text, _theme, name, _kind = line.split("\t")
    if "sector accounts" not in name:
        continue
    day, month_name, year = day_text.split(" ")
    release = dt.date(int(year), MONTHS[month_name], int(day))
    quarter = re.search(r"Q([1-4])/(\d{4})", name)
    months, days = delay((int(quarter.group(2)), int(quarter.group(1)) * 3), release)
    print(f"C7 | Eurostat | {name} | released on {release} | {months} months, {days} days | one release; the other weeks of the calendar were not read")

# ---------------------------------------------------------------- C8 National Bureau of Statistics of China
lines, _kept_day = kept("National Bureau of Statistics of China", "Regular press release calendar of 2026")
header = lines[1].split("\t")
for line in lines[2:5]:
    cells = line.split("\t")
    found = []
    for month_label, cell in zip(header[2:], cells[2:]):
        match = re.fullmatch(r"(\d{1,2})/[A-Z][a-z]{2}", cell)
        if not match:
            continue
        release = dt.date(2026, SHORT[month_label[:3]], int(match.group(1)))
        if cells[1].startswith("Quarterly") or (cells[1] == "National Economic Performance" and release.month in (1, 4, 7, 10)):
            total = release.year * 12 + release.month - 1 - ((release.month - 1) % 3 + 1)      # the last month of the quarter before the release month
            found.append(("quarter", delay((total // 12, total % 12 + 1), release)))
        elif cells[1].startswith("Monthly"):
            total = release.year * 12 + release.month - 2
            found.append(("month", delay((total // 12, total % 12 + 1), release)))
    for rhythm in ("quarter", "month"):
        values = [value for kind, value in found if kind == rhythm]
        if values:
            print(f"C8 | National Bureau of Statistics of China | {cells[1]} | releases of 2026 that present the {rhythm} before (note 2 of the calendar) {len(values)} | {spread(values)}")
sys.exit(0)
