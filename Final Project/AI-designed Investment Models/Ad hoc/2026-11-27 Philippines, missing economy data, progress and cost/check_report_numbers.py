#!/usr/bin/env python3
"""Recomputes the numbers of `report (written by the AI, 2026-11-27).md` of this folder and says for each whether the report holds it.

Written by the AI (Claude Fable 5.2) on 2026-11-27 (the student's rule on numeric checks, decision record, entry 20).
Each check has a name, the value the report states, the value computed here, and the text that must stand in the report.
Where it can, the value is computed here from the project's own files with lines of this script (the PSA files, the company table, the order file and the answers, the tables of usage, the World Bank's series);
where a number is the output of a long computation of another program of this folder (the information of a set of tiers, the spread of a measure), it is read from that program's table, and the check says "table".
`--plant-error NAME` makes the stated value of that check wrong, to show that the check can fail. `--with-notes-file` also reads the SEC's notes file again as a stream (about a minute).
Numbers that the report quotes from the decision record are not recomputed here; the report names their entries.
Output: one labelled line per check. Exit code 1 if a check fails.
"""
from __future__ import annotations

import csv
import importlib.util
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
MORNING = VARIANT / "Ad hoc" / "2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)"
RUN = VARIANT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports"
REPORT = (HERE / "report (written by the AI, 2026-11-27).md").read_text(encoding="utf-8")
PLANT = sys.argv[sys.argv.index("--plant-error") + 1] if "--plant-error" in sys.argv else ""
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")
results = []


def table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def check(name: str, stated, computed, in_report: str | list[str] = "", tolerance: float = 0.0, source: str = "computed here") -> None:
    if name == PLANT:
        stated = stated + 1 if isinstance(stated, (int, float)) else str(stated) + " (planted)"
    if isinstance(stated, (int, float)) and isinstance(computed, (int, float)):
        equal = abs(stated - computed) <= tolerance
    else:
        equal = stated == computed
    texts = [in_report] if isinstance(in_report, str) else in_report
    missing = [text for text in texts if text and text not in REPORT]
    results.append((name, stated, computed, equal and not missing, source, missing))


def tool(name: str):
    spec = importlib.util.spec_from_file_location(f"general_tools_{name}", VARIANT / "General tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


economy = tool("economy_files")
downloads = VARIANT / "Data downloads"

# 1. The PSA files
psa_files = sorted((downloads / "PSA").glob("*.xlsx"))
check("PSA files on disk", 11, len(psa_files), "11 files, 13 sheets")
check("PSA bytes", 236630, sum(path.stat().st_size for path in psa_files), "236,630 bytes")
check("PSA sheets", 13, sum(len(economy.xlsx_sheets(path)) for path in psa_files))
taken = table(HERE / "PSA files taken in.tsv")
check("PSA files with three equal hashes", 11, sum(1 for row in taken if row["hashes_equal"] == "yes" and row["sha256_of_the_original"] == row["sha256_of_the_accepted_file"]), "are equal for all 11")
households = economy.psa_yearly_table(downloads / economy.PSA_YEARLY_TABLES["income and outlay of households including NPISHs"][0], "HH IO")
consumption = economy.psa_series(households, "6. Household final consumption expenditure")
saving = economy.psa_series(households, "12. Gross saving")
income = {year: consumption[year] + saving[year] for year in households["years"]}
check("household gross disposable income 2010", 6998550, round(income["2010"]))
check("household gross disposable income 2025", 22375309, round(income["2025"]))
check("years in the PSA tables", 26, len(households["years"]), "in all 26 years")
check("identity: household income equals its use, years", 26, sum(1 for year in households["years"] if abs(economy.psa_series(households, "Total Income")[year] - economy.psa_series(households, "Total Use of Income")[year]) <= 0.01))
check("identities listed", 11, len(table(HERE / "philippines - identities in the PSA files.tsv")), "Eleven accounting identities")
check("identities that hold in every year", 11, sum(1 for row in table(HERE / "philippines - identities in the PSA files.tsv") if row["years_within_0.01_million_pesos"] == "26"))
countries = economy.world_bank_countries(downloads / "World Bank" / "countries.json")
iso3 = countries["PH"]["iso3"]
inflation = economy.world_bank_values(economy.world_bank_file(downloads, "FP.CPI.TOTL.ZG"))[iso3]
nominal = {year: (income[year] / income[str(int(year) - 1)] - 1) * 100 for year in households["years"][1:]}
real = {year: ((1 + nominal[year] / 100) / (1 + inflation[year] / 100) - 1) * 100 for year in nominal if year in inflation}
span = [str(year) for year in range(2011, 2026)]
check("growth of household income at current prices, mean 2011 to 2025", 8.19, round(statistics.fmean(nominal[year] for year in span), 2), "8.19 percent a year")
check("growth after inflation, mean", 4.72, round(statistics.fmean(real[year] for year in span), 2), "4.72 percent")
check("growth after inflation, standard deviation", 4.54, round(statistics.stdev(real[year] for year in span), 2), "standard deviation 4.54 points")
check("growth after inflation, lowest", -9.87, round(min(real[year] for year in span), 2), "lowest −9.87")
check("growth after inflation, highest", 10.65, round(max(real[year] for year in span), 2), "highest 10.65")


def correlation(pairs):
    mean_x, mean_y = statistics.fmean(x for x, _y in pairs), statistics.fmean(y for _x, y in pairs)
    return sum((x - mean_x) * (y - mean_y) for x, y in pairs) / math.sqrt(sum((x - mean_x) ** 2 for x, _y in pairs) * sum((y - mean_y) ** 2 for _x, y in pairs))


years_ten = [str(year) for year in range(2010, 2026)]
gni = economy.world_bank_values(economy.world_bank_file(downloads, "NY.GNP.PCAP.KD"))[iso3]
spending = economy.world_bank_values(economy.world_bank_file(downloads, "NE.CON.PRVT.KD"))[iso3]
growth_of = lambda values: {year: (values[year] / values[str(int(year) - 1)] - 1) * 100 for year in values if str(int(year) - 1) in values}
check("correlation with GNI per person, 2010 to 2025", 0.959, round(correlation([(real[year], growth_of(gni)[year]) for year in years_ten if year in real and year in growth_of(gni)]), 3), "correlation of 0.959")
check("correlation with real household consumption", 0.894, round(correlation([(real[year], growth_of(spending)[year]) for year in years_ten if year in real and year in growth_of(spending)]), 3), "with 0.894")

# 2. Philippine companies and filings
companies = table(HERE / "companies - home economy and completeness.tsv")
philippine = [row for row in companies if row["home_economy"] == "PH"]
check("Philippine companies", 8, len(philippine), "8 companies")
check("Philippine companies with a symbol", 1, sum(1 for row in philippine if int(row["symbols"] or 0) > 0))
check("Philippine companies with 5 or more fiscal years of profit, small ones", 4, sum(1 for row in philippine if int(row["profit_years_2010_2025"] or 0) >= 5 and row["reporting_currency"] == "USD"), "4 of them have profit for 5 or more fiscal years")
pldt = next(row for row in philippine if row["reporting_currency"] == "PHP")
check("PLDT: fiscal years of profit, symbols, price months", (10, 2, 192), (int(pldt["profit_years_2010_2025"]), int(pldt["symbols"]), int(pldt["price_months_2010_2025"])), "profit for 10 fiscal years, 2 symbols, a price span of 192 months")
filings = table(HERE / "philippines - filings of April 2026 that name the Philippines by geography.tsv")
check("annual filings with any fact naming the Philippines by geography", 8, len(filings), "8 annual filings have any fact", source="table")
check("of them naming the Philippines as a region of revenue", 4, sum(1 for row in filings if row["names_the_philippines_as_a_region_of_revenue"] == "yes"), "4 of the 215", source="table")
check("Philippine shares of revenue", [10.04, 9.4, 8.79, 0.01], sorted((float(row["philippine_share_percent"]) for row in filings if row["philippine_share_percent"]), reverse=True), ["10.04 percent", "9.40", "8.79", "0.01"], source="table")
if "--with-notes-file" in sys.argv:
    import io
    import zipfile
    archive = zipfile.ZipFile(downloads / "SEC notes data sets" / "2026_04_notes.zip")
    lines_of = lambda member: (line.rstrip("\r\n").split("\t") for line in io.TextIOWrapper(archive.open(member), encoding="utf-8", errors="replace", newline=""))
    geography = {}
    rows = lines_of("dim.tsv")
    next(rows)
    for fields in rows:
        if len(fields) >= 2 and fields[1]:
            pairs = [pair.split("=", 1) for pair in fields[1].split(";") if "=" in pair]
            if len(pairs) == 1 and "eograph" in pairs[0][0]:
                geography[fields[0]] = pairs[0][1]
    rows = lines_of("sub.tsv")
    position = {name: index for index, name in enumerate(next(rows))}
    annual = {fields[position["adsh"]] for fields in rows if fields[position["form"]] in ("10-K", "20-F", "40-F")}
    rows = lines_of("num.tsv")
    position = {name: index for index, name in enumerate(next(rows))}
    tags = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet", "Revenue", "RevenueFromContractsWithCustomers")
    with_revenue, with_geography = set(), set()
    for fields in rows:
        if fields[position["adsh"]] in annual and fields[position["tag"]] in tags:
            with_revenue.add(fields[position["adsh"]])
            if fields[position["dimh"]] in geography:
                with_geography.add(fields[position["adsh"]])
    check("notes file: annual filings; with revenue; with revenue by geography alone", (725, 651, 215), (len(annual), len(with_revenue), len(with_geography)), ["725 annual filings", "651 with revenue", "215 with revenue split"])

# 3. Tiers and readings
economies = table(HERE / "economies - companies, series on disk, sources read, tier.tsv")
morning = {row["home_economy"]: row["tier"][:1] for row in table(MORNING / "economies - companies, series on disk, sources read, tier.tsv")}
with_company = [row for row in economies if int(row["companies"]) > 0 and row["home_economy"] != "(none)"]
by_tier = Counter(row["tier"][:1] for row in with_company)
check("economies with a company by tier", {"A": 22, "B": 16, "C": 3, "D": 26, "E": 9}, dict(sorted(by_tier.items())), "A 22 economies with a company")
tier_of = {row["home_economy"]: row["tier"][:1] for row in economies}
for row in companies:
    row["tier"] = tier_of[row["home_economy"]] if row["home_economy"] else "U"
check("companies by tier", {"A": 16424, "B": 829, "C": 952, "D": 85, "E": 61, "U": 2966}, dict(sorted(Counter(row["tier"] for row in companies).items())), ["16,424 companies", "B 16 (829)", "C 3 (952)", "D 26 (85)", "E 9 (61)"])
check("economies that moved up", 10, sum(1 for row in with_company if morning.get(row["home_economy"]) and morning[row["home_economy"]] > row["tier"][:1]), "Ten economies moved up")
readings = table(HERE / "sources read by program (all areas).tsv")
hand = {row["reading"]: int(row["areas_with_series"]) for row in table(MORNING / "sources read on 2026-11-27 at DBnomics.tsv")}
check("lists of areas on disk", 25, len(readings), "25 files")
check("morning counts equal to the counts from the files", 18, sum(1 for row in readings if row["reading"] in hand and hand[row["reading"]] == int(row["areas_with_series"])), "All 18 counts")

# 4. Progress
paths = Counter((row["data_path"], row["tier"] != "U") for row in companies)
for path, total, inside in (("tagged facts, profit by fiscal year", 15572, 15304), ("tagged facts, no profit by fiscal year", 1568, 1379), ("report text", 2013, 1658), ("statement files only", 140, 10), ("none of these", 2024, 0)):
    check(f"data path: {path}", (total, inside), (paths[(path, True)] + paths[(path, False)], paths[(path, True)]), [f"{total:,}", f"{inside:,}"])
check("companies with a home economy", 18351, sum(1 for row in companies if row["tier"] != "U"), "18,351")
order = [line.strip() for line in (RUN / "spot checks" / "order of the spot checks.txt").read_text(encoding="utf-8").split("\n") if line.strip()]
answered = {path.stem for path in (RUN / "spot checks" / "answers").glob("*.tsv")}
by_number = {row["company_number"]: row for row in companies}
open_lines = [number for number in order if number not in answered]
check("requests; with an answer; without", (1823, 1013, 810), (len(order), len(order) - len(open_lines), len(open_lines)), ["1,013 of its 1,823 requests", "810 requests"])
inside = [number for number in open_lines if by_number[number]["tier"] != "U"]
check("requests without an answer in tiers A to E; with a symbol", (722, 49), (len(inside), sum(1 for number in inside if int(by_number[number]["symbols"] or 0) > 0)), ["722 requests", "49 of the 722"])
check("requests without an answer by tier", {"A": 638, "B": 33, "C": 44, "D": 7, "U": 88}, dict(sorted(Counter(by_number[number]["tier"] for number in open_lines).items())), "| A | 638 | 46 |")
check("requests without an answer and with a symbol, all", 58, sum(1 for number in open_lines if int(by_number[number]["symbols"] or 0) > 0), "| All | 810 | 58 |")
check("text-path companies with a symbol", 153, sum(1 for row in companies if row["data_path"] == "report text" and int(row["symbols"] or 0) > 0), "153 of the 2,013 companies")
statuses = Counter()
for path in (RUN / "spot checks" / "answers").glob("*.tsv"):
    statuses.update((row.get("status") or "").strip() for row in table(path))
check("answer lines by status", (5475, 4086, 1265, 124), (sum(statuses.values()), statuses["found"], statuses["not disclosed"], statuses["unclear"]), "5,475 answer lines: 4,086 found, 1,265 not disclosed, 124 unclear")
check("values accepted by programs; settled by identity", (6970, 69), (len(table(RUN / "spot checks" / "accepted values.tsv")), len(table(RUN / "spot checks" / "settled by identity.tsv"))), "6,970 values, and 69 settled")
profit_rows = table(VARIANT / "Processed data" / "Company profit" / "profit by company and year.tsv")
check("profit values", 131288, len(profit_rows), "131,288 values")
check("profit values for fiscal years 2010 to 2025", 120011, sum(int(row["profit_years_2010_2025"] or 0) for row in companies if row["data_path"] == "tagged facts, profit by fiscal year"), "120,011 of them")
check("share of profit values compared with a second table, percent", 43, round(56732 / len(profit_rows) * 100), "43 percent of its values")
check("picks of the pattern reader", 16361, len(table(VARIANT / "Processed data" / "Values from report text" / "chosen values.tsv")), "16,361 picks")
core = [row for row in companies if row["data_path"] == "tagged facts, profit by fiscal year" and int(row["years_with_profit_and_price"] or 0) >= 5 and row["kind"] not in NOT_OPERATING and row["finer_kind"] not in NOT_OPERATING]
check("companies with profit, 5 or more years with a price, operating", 6010, len(core), "6,010 companies")
core_inside = [row for row in core if row["tier"] != "U"]
check("of them with a home economy, by tier", (5940, {"A": 5447, "B": 243, "C": 214, "D": 17, "E": 19}), (len(core_inside), dict(sorted(Counter(row["tier"] for row in core_inside).items()))), "5,447 in tier A, 243 in B, 214 in C, 17 in D, 19 in E")
check("symbols of the 5,940; months at 500", (7729, 15.5), (sum(int(row["symbols"]) for row in core_inside), round(sum(int(row["symbols"]) for row in core_inside) / 500, 1)), ["7,729 symbols", "15.5 months"])
abroad = [row for row in core_inside if row["tier"] in "ABC" and row["home_economy"] != "US"]
home = [row for row in core_inside if row["home_economy"] == "US"]
per_company = sum(int(row["symbols"]) for row in home) / len(home)
check("outside the United States in tiers A to C: companies, symbols, months", (923, 1323, 2.6), (len(abroad), sum(int(row["symbols"]) for row in abroad), round(sum(int(row["symbols"]) for row in abroad) / 500, 1)), ["923 companies", "1,323 symbols (2.6 months)"])
check("symbols with 500 U.S. companies; months", (1961, 3.9), (round(sum(int(row["symbols"]) for row in abroad) + 500 * per_company), round((sum(int(row["symbols"]) for row in abroad) + 500 * per_company) / 500, 1)), "about 1,961 symbols (3.9 months)")
record = (HERE / "correctness checks on record (by a helper agent, Sonnet 5.5).md").read_text(encoding="utf-8").split("\n")
check("helper agent's rows: checks, products, open points", (55, 16, 37), tuple(sum(1 for line in record if line.startswith(f"| {letter}") and line[3:4].isdigit()) for letter in "KPT"), "55 checks, 16 products, 37 open points")

# 5. Features, spread, information
features = {row["set"]: row for row in table(HERE / "ablation - features kept by each set.tsv")}
sizes = {row["company_number"]: row for row in table(HERE / "sizes in U.S. dollars of companies that report in another currency.tsv")}
check("companies reporting in another currency: all, converted", (875, 865), (len(sizes), sum(1 for row in sizes.values() if row["largest_total_assets_usd"])), "865 of 875 companies")
affected = [row for row in core_inside if row["reporting_currency"] not in ("", "USD") and row["largest_total_assets"] == "below 10 million"]


def group(number: str) -> str:
    value = float(sizes[number]["largest_total_assets_usd"] or 0)
    return "unknown" if value <= 0 else "below 10 million" if value < 1e7 else "10 to 100 million" if value < 1e8 else "100 million to 1 billion" if value < 1e9 else "1 to 10 billion" if value < 1e10 else "10 billion or more"


moved = Counter(group(row["company_number"]) for row in affected)
check("companies put into the wrong size group in the morning; where they belong", (228, 114, 54, 41, 12, 5, 2), (len(affected), moved["10 billion or more"], moved["1 to 10 billion"], moved["100 million to 1 billion"], moved["10 to 100 million"], moved["below 10 million"], moved["unknown"]), ["228 were affected", "114 of them"])
for name, stated in (("tiers A to E (every company with a home economy)", (5940, 49, 959, 26, "6.58", 10, "1.096")), ("tiers A to D", (5921, 45, 940, 25, "6.52", 10, "1.096")), ("tiers A to C", (5904, 37, 923, 23, "6.45", 10, "1.096")),
                     ("tiers A and B", (5690, 34, 709, 21, "4.71", 9, "1.098")), ("tier A", (5447, 20, 466, 9, "3.47", 9, "1.092")), ("United States only", (4981, 1, 0, 1, "0.00", 9, "1.062"))):
    members = [row for row in core_inside if (name.startswith("tiers A to E") or (name == "tiers A to D" and row["tier"] in "ABCD") or (name == "tiers A to C" and row["tier"] in "ABC") or (name == "tiers A and B" and row["tier"] in "AB") or (name == "tier A" and row["tier"] == "A") or (name == "United States only" and row["home_economy"] == "US"))]
    row = features[name]
    computed = (len(members), len({m["home_economy"] for m in members}), sum(1 for m in members if m["home_economy"] != "US"), len({m["reporting_currency"] for m in members}), f"{sum(1 for m in members if m['reporting_currency'] != 'USD') / len(members) * 100:.2f}", int(row["industry_divisions_with_30_or_more"]), row["spread_of_log10_size"])
    check(f"features of the set: {name}", stated, computed, f"| {stated[0]:,} | {stated[1]} | {stated[2]} | {stated[3]} | {stated[4]} | {stated[5]} | {stated[6]} |")
check("percent filing form 20-F or 40-F, tiers A to E and United States", ("13.27", "0.60"), (features["tiers A to E (every company with a home economy)"]["percent_filing_form_20-F_or_40-F"], features["United States only"]["percent_filing_form_20-F_or_40-F"]), ["13.27 percent", "0.60 percent"], source="table")
spread = {row["set"]: row for row in table(HERE / "ablation - spread of economy measures by set.tsv") if row["measure"].startswith("GDP growth")}
for name, stated in (("tiers A to E (every company with a home economy)", ("2.054", "1.269", "38.2")), ("tiers A to C", ("2.011", "1.206", "36.0")), ("tiers A and B", ("1.872", "0.919", "24.1")), ("tier A", ("1.804", "0.801", "19.7")), ("United States only", ("1.559", "0.000", "0.0"))):
    check(f"spread of GDP growth: {name}", stated, (spread[name]["spread_over_all_company_years"], spread[name]["spread_between_economies_within_a_year"], spread[name]["share_of_the_variance_that_lies_between_economies_percent"]), f"| {stated[0]} | {stated[1]} | {stated[2]} |", source="table")
usa = economy.world_bank_values(economy.world_bank_file(downloads, "NY.GDP.MKTP.KD.ZG"))[countries["US"]["iso3"]]
check("spread of GDP growth of the United States over 2011 to 2025", 1.559, round(statistics.pstdev(usa[year] for year in span), 3))
information = [row for row in table(HERE / "ablation - information on a slope by set.tsv") if row["base"].startswith("every") and row["measure"].startswith("GDP growth") and row["T2_used"] == "T2 from all cells"]
t2 = float(information[0]["T2"])
check("T2 and its root", (8.43, 2.9), (round(t2, 2), round(math.sqrt(t2), 2)), ["T2 = 8.43", "2.90 points"], source="table")
cells = {row["year"]: (int(row["pairs_of_fiscal_years"]), float(row["share_with_higher_profit_percent"])) for row in table(MORNING / "usefulness - profit outcomes by home economy and year (training side).tsv") if row["home_economy"] == "US"}
v1 = 2498.3
mean_x = statistics.fmean(usa[year] for year in cells)
sum_xx = sum((usa[year] - mean_x) ** 2 for year in cells)
slope = sum((usa[year] - mean_x) * cells[year][1] for year in cells) / sum_xx
residual = sum((cells[year][1] - statistics.fmean(p for _n, p in cells.values()) - slope * (usa[year] - mean_x)) ** 2 for year in cells)
check("United States: plain slope and its standard error", (1.573, 0.49), (round(slope, 3), round(math.sqrt(residual / (len(cells) - 2) / sum_xx), 3)), "the morning's plain regression gave 0.490")
info_us = lambda cap: sum((usa[year] - mean_x) ** 2 / (t2 + v1 / min(cells[year][0], cap)) for year in cells)
check("United States: standard error of the slope under the model", 0.497, round(1 / math.sqrt(info_us(10 ** 9)), 3), "standard error of 0.497")
check("United States with at most 1,000 pairs a year: percent, standard error", (82.4, 0.547), (round(info_us(1000) / info_us(10 ** 9) * 100, 1), round(1 / math.sqrt(info_us(1000)), 3)), "82.4 percent of its information (standard error 0.547 against 0.497)")
check("United States with at most 500 pairs a year: percent, standard error", (67.1, 0.607), (round(info_us(500) / info_us(10 ** 9) * 100, 1), round(1 / math.sqrt(info_us(500)), 3)), "67.1 percent (0.607)")
check("pairs at which a cell has half of its largest weight", 296, round(v1 / t2), "296 pairs")
for size, weight, gain in ((5, 1.66, "0.0010083"), (20, 6.32, "0.0009150"), (100, 25.22, "0.0005830"), (1000, 77.13, "0.0000545"), (4500, 93.82, "0.0000040")):
    spread_x = sum_xx / (len(cells) - 1)
    check(f"one more pair in a cell of {size}", (weight, gain), (round(t2 / (t2 + v1 / size) * 100, 2), f"{spread_x * v1 / (t2 * size + v1) ** 2:.7f}"), f"| {size:,} | {weight} | {gain} |")
check("ratio of the gain at 5 pairs to the gain at 4,500, rounded to tens", 250, round(((t2 * 4500 + v1) / (t2 * 5 + v1)) ** 2 / 10) * 10, "about 250 times")
variants = table(HERE / "ablation - information on the slope of GDP growth, with extreme values and small cells taken out.tsv")
lookup = {(row["cells_used"].split(" (")[0], row["set"]): (row["percent_of_the_full_set"], row["percent_of_the_full_set_two_way"] or "0") for row in variants}
stated_shares = {"tiers A to D": "99.6; 99.0 | 99.4; 98.3 | 99.7; 99.2 | 100; 100", "tiers A to C": "82.9; 71.3 | 95.5; 92.0 | 99.7; 99.2 | 100; 100", "tiers A and B": "75.6; 59.6 | 84.5; 71.3 | 90.8; 82.5 | 90.7; 83.2",
                 "tier A": "54.1; 43.1 | 55.3; 39.4 | 65.6; 60.2 | 69.0; 63.9", "United States only": "8.8; 0 | 15.9; 0 | 10.8; 0 | 14.2; 0"}
short = lambda text: text[:-2] if text.endswith(".0") and text in ("100.0", "0.0") else text
for name, stated in stated_shares.items():
    computed = " | ".join(f"{short(lookup[(variant, name)][0])}; {short(lookup[(variant, name)][1])}" for variant in ("every cell", "GDP growth held within its 5th and 95th percentile over the cells", "cells with 5 or more pairs", "cells with 20 or more pairs"))
    check(f"shares of the information: {name}", stated, computed, f"| {stated} |", source="table")
top = table(HERE / "ablation - the cells that give most information on the slope of GDP growth.tsv")
macao = [(row["year"], row["pairs"], row["GDP_growth_percent"], row["percent_of_all_information"]) for row in top if row["home_economy"] == "MO"]
check("Macao's two cells", [("2020", "2", "-54.40", "5.38"), ("2023", "1", "75.31", "4.72")], macao, ["−54.40 percent, 2 pairs", "+75.31 percent, 1 pair", "5.38 and 4.72 percent"], source="table")
check("the 15 cells that give most, percent of all information", "52.98", top[-1]["running_percent"], "53.0 percent", source="table")

# 6. Cost and time
agents = [row for row in table(HERE / "helper agents - tokens, time and effort.tsv")]
reads = [row for row in agents if row["kind_of_job"] == "v3 with search hits" and row["effort_asked"] == "high"]
costs = sorted(float(row["cost_usd_at_list_prices"]) for row in reads)
check("helper agents measured", 1293, len(agents), "1,293 agents")
ours = {row["description"]: row for row in agents if row["description"] in ("Correctness checks on record", "Economy sources, Asia-Pacific", "Economy sources, other regions")}
check("cost of this job's three helper agents at list prices", ("7.53", "5.42", "7.06", "20.01"), tuple(f"{float(ours[name]['cost_usd_at_list_prices']):.2f}" for name in ("Correctness checks on record", "Economy sources, Asia-Pacific", "Economy sources, other regions")) + (f"{sum(float(row['cost_usd_at_list_prices']) for row in ours.values()):.2f}",), "7.53, 5.42 and 7.06 U.S. dollars, 20.01 together")
check("effort written for this job's helper agents", {"max"}, {row["effort_in_transcript"].split(":")[0] for row in ours.values()})
check("tokens of every kind of this job's helper agents, millions", ("29.9", "27.7", "25.7"), tuple(f"{int(ours[name]['all_tokens']) / 1e6:.1f}" for name in ("Correctness checks on record", "Economy sources, Asia-Pacific", "Economy sources, other regions")), "29.9, 27.7 and 25.7 million tokens")
check("agent reads measured; mean tokens; percent read from the cache", (774, 387462, 89.2), (len(reads), round(statistics.fmean(int(row["all_tokens"]) for row in reads)), round(sum(int(row["cache_read_tokens"]) for row in reads) / sum(int(row["all_tokens"]) for row in reads) * 100, 1)), ["| 774 | 108 |", "387,462 (89.2 percent read from the cache)"])
check("cost of an agent read: mean, median, ninth decile", (0.1592, 0.153, 0.193), (round(statistics.fmean(costs), 4), round(statistics.median(costs), 4), round(costs[len(costs) * 9 // 10], 4)), "0.1592; 0.1530; 0.1930")
whole = sorted(float(row["cost_usd_at_list_prices"]) for row in agents if row["kind_of_job"] == "reference read" and row["effort_asked"] == "(not given)")
check("cost of a whole-report read: agents, mean, median, ninth decile", (108, 0.5994, 0.485, 1.1158), (len(whole), round(statistics.fmean(whole), 4), round(statistics.median(whole), 4), round(whole[len(whole) * 9 // 10], 4)), "0.5994; 0.4850; 1.1158")
check("whole-report read against read with search hits", 3.8, round(statistics.fmean(whole) / statistics.fmean(costs), 1), "3.8 times")
check("effort written for agents started without a setting", {"medium"}, {row["effort_in_transcript"].split(":")[0] for row in agents if row["effort_asked"] == "(not given)"}, 'it is "medium"')
stretches = []
for row in table(HERE / "usage between two readings.tsv"):
    kinds = [part.split(": ")[0] for part in row["agent_launches_by_kind"].split("; ") if part]
    models = [part.split(": ")[0] for part in row["main_session_tokens_by_model"].split("; ") if part]
    if int(row["agent_launches"]) >= 10 and kinds and all(kind.startswith("v3 with search hits") and "effort high" in kind for kind in kinds) and models == ["claude-sonnet-5-5"]:
        cache_read = int(row["main_session_tokens_by_model"].split("cache read ")[1].split(",")[0])
        stretches.append((int(row["agent_launches"]), float(row["minutes"]), int(row["five_hour_points"]), int(row["weekly_all_points"]), cache_read))
launches = sum(item[0] for item in stretches)
per_minute, per_five, per_week = sum(item[1] for item in stretches) / launches, sum(item[2] for item in stretches) / launches, sum(item[3] for item in stretches) / launches
check("stretches; reads; per read: minutes, 5-hour points, weekly points", (11, 212, 0.426, 0.2075, 0.0283), (len(stretches), launches, round(per_minute, 3), round(per_five, 4), round(per_week, 4)), ["11 stretches", "212 reads", "0.426 minutes, 0.2075 points of the 5-hour limit, 0.0283 points"])
check("lowest and highest 5-hour points per read between stretches", (0.1538, 0.275), (round(min(item[2] / item[0] for item in stretches), 4), round(max(item[2] / item[0] for item in stretches), 4)), "from 0.1538 to 0.2750")
check("main session: tokens read from its cache per agent", 1448242, round(sum(item[4] for item in stretches) / launches), "1,448,242 tokens")
estimate = {row["tier"]: row for row in table(HERE / "estimate - remaining agent reads by tier.tsv")}
mean_cost = statistics.fmean(costs)
check("remaining reads of tiers A to E: agents' dollars, hours, 5-hour limits, weekly points", ("114.94", "5.13", "1.50", "20.4"), (f"{722 * mean_cost:.2f}", f"{722 * per_minute / 60:.2f}", f"{722 * per_five / 100:.2f}", f"{722 * per_week:.1f}"), "| A to E | 722 | 49 | 114.94; 228.61 | 5.13 | 1.50 | 20.4 |")
check("remaining reads, all: dollars with the main session, hours, limits, weekly points", ("256.48", "5.76", "1.68", "22.9"), (estimate["all"]["together_usd"], estimate["all"]["running_hours"], estimate["all"]["five_hour_limits_used"], estimate["all"]["weekly_limit_points"]), "| All | 810 | 58 | 128.95; 256.48 | 5.76 | 1.68 | 22.9 |", source="table")
check("if a program starts the agents, tiers A to E: 5-hour limits and weekly points", ("0.75", "10.3"), (estimate["A to E"]["if_a_program_starts_the_agents_five_hour_limits"], estimate["A to E"]["if_a_program_starts_the_agents_weekly_points"]), "0.75 five-hour limits and 10.3 weekly points", source="table")
per_window = 100 / per_five
check("reads in one 5-hour limit; clock hours for 722 reads", (482, 6.7), (round(per_window), round(5 + (722 - per_window) * per_minute / 60, 1)), ["about 482 reads", "about 6.7 hours"])
usage = table(HERE / "usage readings in the transcripts.tsv")
check("usage readings", 122, len(usage), "122 readings")
session = [row for row in usage if row["transcript"] == "97b6682f"]
fall = [(earlier["weekly_all_percent"], later["weekly_all_percent"], earlier["time_local"][11:16], later["time_local"][11:16]) for earlier, later in zip(session, session[1:]) if earlier["weekly_resets"][:10] == later["weekly_resets"][:10] and int(later["weekly_all_percent"]) < int(earlier["weekly_all_percent"]) - 20]
check("fall of the weekly percentage without a reset", [("74", "28", "14:29", "15:04")], fall, "fell from 74 to 28 between two readings on 2026-11-26 (14:29 and 15:04)")
before, after = next(row for row in session if row["time_local"].startswith("2026-11-27 09:36")), next(row for row in session if row["time_local"].startswith("2026-11-27 10:38"))
check("points used by the morning's analysis: 5-hour, weekly, weekly for Fable", (21, 3, 7), (int(after["five_hour_percent"]) - int(before["five_hour_percent"]), int(after["weekly_all_percent"]) - int(before["weekly_all_percent"]), int(after["weekly_fable_percent"]) - int(before["weekly_fable_percent"])), "21 points of a 5-hour limit, 3 weekly points for all models and 7 for Fable")

# 7. What "no stock symbol" means (section 12)
check("companies without a symbol in the key", 11684, sum(1 for row in companies if row["listing"] == "no symbol"), "the 11,684 companies without a symbol")
key_rows = table(VARIANT / "Processed data" / "Ticker to company key" / "key.tsv")
check("key: current tickers; of them over the counter; ended stocks", (10400, 2574, 3981), (sum(1 for row in key_rows if row["state"] == "current"), sum(1 for row in key_rows if row["state"] == "current" and row["exchange"] == "OTC"), sum(1 for row in key_rows if row["state"] == "ended")), ["10,400 current tickers", "2,574 of them", "3,981 ended stocks"])
check("ended stocks of the vendor's list that were not tied", 3569, 7550 - sum(1 for row in key_rows if row["state"] == "ended"), "3,569 ended stocks")
floats = table(HERE / "companies without a symbol in the key that state a public float above zero.tsv")
size = Counter("below 1 million" if float(row["largest_public_float"]) < 1e6 else "1 to 10 million" if float(row["largest_public_float"]) < 1e7 else "10 to 100 million" if float(row["largest_public_float"]) < 1e8 else "100 million or more" for row in floats)
check("no symbol, public float above zero: companies; by size; in dollars", (4939, 1681, 1736, 1027, 495, 4923), (len(floats), size["100 million or more"], size["10 to 100 million"], size["1 to 10 million"], size["below 1 million"], sum(1 for row in floats if row["unit"] == "USD")), ["| 4,939 |", "U.S. dollars for 4,923) for 1,681 companies, 10 to 100 million for 1,736, 1 to 10 million for 1,027 and below 1 million for 495"], source="table")
with_profit = [row for row in floats if row["data_path"] == "tagged facts, profit by fiscal year"]
check("of them with profit by fiscal year; with 5 or more years of a public float", (4794, 1641), (len(with_profit), sum(1 for row in with_profit if int(row["years_with_a_public_float_above_zero"]) >= 5)), "4,794 of them have profit by fiscal year, and 1,641 of those", source="table")
check("of them by year of the last report", (612, 2523, 1804), (sum(1 for row in floats if int(row["last_report_year"]) <= 2012), sum(1 for row in floats if 2013 <= int(row["last_report_year"]) <= 2019), sum(1 for row in floats if int(row["last_report_year"]) >= 2020)), "612 filed their last report in 2012 or earlier, 2,523 between 2013 and 2019, and 1,804 in 2020 or later", source="table")
words = [row for row in table(HERE / "report texts - words on a trading symbol and a market.tsv") if row["listing_in_the_key"] == "no symbol"]
yes = lambda row, column: row[column] == "yes"
check("report texts of companies without a symbol: all; symbol words; a market; both; no public market; that and no symbol words; none", (1860, 1062, 1586, 1047, 525, 361, 218),
      (len(words), sum(yes(row, "words_for_a_trading_symbol") for row in words), sum(yes(row, "names_a_market") for row in words), sum(yes(row, "words_for_a_trading_symbol") and yes(row, "names_a_market") for row in words), sum(yes(row, "says_no_public_market") for row in words),
       sum(yes(row, "says_no_public_market") and not yes(row, "words_for_a_trading_symbol") for row in words), sum(not yes(row, "words_for_a_trading_symbol") and not yes(row, "names_a_market") and not yes(row, "says_no_public_market") for row in words)),
      ["| 1,047 |", "1,062 use words for a trading symbol, 1,586 name a market, 525 say that there is no public market, 361 say so and use no words for a symbol, and 218 have none"], source="table")
import io as io_for_tickers
import zipfile as zipfile_for_tickers
with zipfile_for_tickers.ZipFile(downloads / "Tiingo" / "supported_tickers.zip") as tickers_archive:
    ticker_rows = list(csv.DictReader(io_for_tickers.TextIOWrapper(tickers_archive.open(tickers_archive.namelist()[0]), encoding="utf-8")))
check("vendor's ticker list: marked PINK; over-the-counter tickers whose last date is 2015 or earlier", (20268, 104), (sum(1 for row in ticker_rows if row["exchange"] == "PINK"), sum(1 for row in ticker_rows if row["exchange"] in ("OTCBB", "PINK", "OTCMKTS", "OTCQB", "OTCQX", "OTCGREY", "EXPM") and row["endDate"][:4] and row["endDate"][:4] <= "2015")), ["20,268 tickers", "only 104 over-the-counter tickers"])
with open(downloads / "Alpha Vantage" / "listing status delisted (second request).csv", encoding="utf-8", newline="") as delisted_file:
    delisted_exchanges = sorted({row["exchange"] for row in csv.DictReader(delisted_file)})
check("exchanges in the vendor's list of delisted stocks", ["AMEX", "BATS", "NASDAQ", "NYSE", "NYSE ARCA", "NYSE MKT"], delisted_exchanges, "six exchanges (NASDAQ, NYSE, NYSE ARCA, BATS, NYSE MKT, AMEX)")
check("companies with profit by fiscal year and a symbol", 8967, sum(1 for row in companies if row["data_path"] == "tagged facts, profit by fiscal year" and int(row["symbols"] or 0) > 0), "8,967 with a symbol")

# 8. Missing measures and the pick (sections 13 and 14)
ways = {(row["data"].split(",")[1].strip() if row["data"].startswith("SIMULATED") else "real", row["way"]): row for row in table(HERE / "missing measure - four ways compared.tsv")}
for case, way, stated in (("x hidden at random", "zero", ("-3.585", "61.7", "-1.5498")), ("x hidden at random", "mean", ("0.127", "79.5", "-1.2329")), ("x hidden at random", "flag", ("0.208", "79.5", "-1.2336")), ("x hidden at random", "spread", ("0.208", "90.5", "-1.1997")),
                          ("x hidden more often where it is low", "zero", ("-2.440", "71.8", "-1.3926")), ("x hidden more often where it is low", "mean", ("1.733", "73.8", "-1.3197")), ("x hidden more often where it is low", "flag", ("-0.256", "78.8", "-1.2471")), ("x hidden more often where it is low", "spread", ("-0.256", "88.9", "-1.2084"))):
    row = ways[(case, way)]
    check(f"missing measure, simulated, {case}, {way}", stated, (row["mean_error_points"], row["percent_inside_the_90_percent_interval"], row["score_mean_log10_density"]), f"| {stated[0].replace('-', '−')} | {stated[1]} | {stated[2].replace('-', '−')} |", source="table")
check("missing measure, real cells: hidden cells predicted; lowest and highest score", (20, "-1.5115", "-1.4986"), (int(ways[("real", "zero")]["cells_with_x_hidden"]), min((row["score_mean_log10_density"] for key, row in ways.items() if key[0] == "real"), key=float), max((row["score_mean_log10_density"] for key, row in ways.items() if key[0] == "real"), key=float)), "−1.4986 to −1.5115", source="table")
for row, stated in zip(table(HERE / "pick - information kept when the United States is cut.tsv"), (("100", "2.2", "86.8", "95.2"), ("250", "5.5", "90.8", "96.9"), ("500", "10.9", "94.1", "98.1"), ("1000", "21.8", "96.8", "99.0"), ("2000", "43.6", "98.8", "99.6"))):
    check(f"pick: United States cut to {stated[0]} pairs a year", stated, (row["united_states_pairs_a_year_at_most"], row["percent_of_the_pairs_of_the_united_states_kept"], row["information_kept_percent_economy_levels_free"], row["information_kept_percent_economy_and_year_levels_free"]), f"| {int(stated[0]):,} | {stated[1]} | {stated[2]}; {stated[3]} |", source="table")
covered_core = [row for row in core_inside if row["tier"] in "ABC"]
outside_us = sum(1 for row in covered_core if row["home_economy"] != "US")
check("pick: covered core companies; outside the United States; standard error factors", (5904, 923, "2.04", "1.75", "1.42"), (len(covered_core), outside_us) + tuple(f"{math.sqrt(len(covered_core) / (outside_us + number)):.2f}" for number in (500, 1000, 2000)), ["5,904 covered companies", "2.04 times", "1.75 times", "1.42 times"])

failed = 0
for name, stated, computed, passed, source, missing in results:
    failed += not passed
    print(f"{name} | stated {stated} | {source} {computed} | {'pass' if passed else 'FAIL'}" + (f" | not in the report: {missing}" if missing else ""))
print(f"checks | {len(results)} | failed | {failed}")
sys.exit(1 if failed else 0)
