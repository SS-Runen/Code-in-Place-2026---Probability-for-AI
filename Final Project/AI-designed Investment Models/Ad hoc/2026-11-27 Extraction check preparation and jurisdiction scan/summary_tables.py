"""Tables on how diverse and how complete the extracted data are, by group of companies and by extraction path.

Written by the AI (Claude Opus 5.5) on 2026-11-27 for the student's order to describe how diverse and well suited the data
are to the research goals, to check completeness against the goals, and to find the features that may change the quality
of an extraction. It counts; it judges nothing.

Reads (read-only): <this folder>/company features.tsv and economic data on disk by country.tsv (written by the two scripts
beside it); Processed data/Company profit/profit by company and year.tsv; Processed data/Ticker to company key/key.tsv;
the spot-check answer files.
Writes the tab-separated tables named in OUTPUTS into --out-folder; refuses to replace any of them unless --overwrite is given.
Prints "label | number" lines.

Groups (a company can be in several):
  all            every company of the company list (21,317)
  profit_years   companies with at least one fiscal year of profit read from tagged facts
  text_path      companies whose values are read from report text (no tagged facts)
  text_run       the reports of the run on the remaining reports
  spot_order     companies with a spot-check request (the order file)
  answered       companies whose spot-check answer file exists
"""

import argparse
import csv
import os
import sys

csv.field_size_limit(10_000_000)

OUTPUTS = {
    "groups": "summary - groups by feature.tsv",
    "profit_years": "summary - companies with profit by fiscal year.tsv",
    "statuses": "summary - spot-check statuses by version and item.tsv",
    "text_run": "summary - text run by report form and year.tsv",
}
GROUPS = ("all", "profit_years", "text_path", "text_run", "spot_order", "answered")


def read_tsv(path):
    """Return the rows of a tab-separated file with a header as a list of dicts."""
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def groups_of(row):
    """Return the groups a company row belongs to."""
    found = ["all"]
    if row["fiscal_years_with_profit"] not in ("", "0"):
        found.append("profit_years")
    if row["in_text_path"] == "yes":
        found.append("text_path")
    if row["in_run"] == "yes":
        found.append("text_run")
    if row["spot_check_line"]:
        found.append("spot_order")
    if row["answered"] == "yes":
        found.append("answered")
    return found


def year_bucket(quarter):
    """Return the year of a quarter label like 2012Q3 as a bucket label."""
    if not quarter:
        return "(none)"
    year = int(quarter[:4])
    if year <= 2011:
        return "2010-2011"
    if year <= 2015:
        return "2012-2015"
    if year <= 2020:
        return "2016-2020"
    return "2021-2026"


def features_of(row, tier_of_country, in_key):
    """Return {feature: value} for one company row; the features counted by group."""
    country = row["country_in_company_list"] or row["country_on_cover_page"]
    return {
        "industry division": row["industry_division"] or "(none)",
        "size category": row["size_category"] or "(none)",
        "economy tier of the address country": tier_of_country.get(country or "(unknown)", "no country known"),
        "address country United States": "yes" if country == "US" else ("no country known" if not country else "no"),
        "first quarter with a report": year_bucket(row["first_quarter"]),
        "last quarter with a report": year_bucket(row["last_quarter"]),
        "side of the master split": row["side"] or "(none)",
        "symbol in the ticker key": "yes" if row["company"] in in_key else "no",
        "kind (essential items)": row["kind"] or "(none)",
    }


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--variant", required=True)
    parser.add_argument("--here", required=True, help="this folder, where the two input tables lie")
    parser.add_argument("--out-folder", required=True)
    parser.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args(argv)
    for name in OUTPUTS.values():
        path = os.path.join(arguments.out_folder, name)
        if os.path.exists(path) and not arguments.overwrite:
            sys.exit(f"refused: {path} exists; give --overwrite to replace it")
    v = arguments.variant
    features = read_tsv(os.path.join(arguments.here, "company features.tsv"))
    economy = read_tsv(os.path.join(arguments.here, "economic data on disk by country.tsv"))
    tier_of_country = {row["country"]: row["tier"] for row in economy}
    key_rows = read_tsv(os.path.join(v, "Processed data/Ticker to company key/key.tsv"))
    in_key = {row["company_number"] for row in key_rows}

    # 1. Groups by feature.
    counts = {}
    group_sizes = dict.fromkeys(GROUPS, 0)
    for row in features:
        groups = groups_of(row)
        for group in groups:
            group_sizes[group] += 1
        for feature, value in features_of(row, tier_of_country, in_key).items():
            for group in groups:
                counts[(feature, value, group)] = counts.get((feature, value, group), 0) + 1
    with open(os.path.join(arguments.out_folder, OUTPUTS["groups"]), "w", encoding="utf-8") as out:
        out.write("feature\tvalue\t" + "\t".join(GROUPS) + "\n")
        out.write("(group size)\t\t" + "\t".join(str(group_sizes[g]) for g in GROUPS) + "\n")
        for feature, value in sorted({(f, v) for f, v, _ in counts}):
            out.write(f"{feature}\t{value}\t" + "\t".join(str(counts.get((feature, value, g), 0)) for g in GROUPS) + "\n")

    # 2. Companies with profit by fiscal year (year of the fiscal year end).
    by_year = {}
    for row in read_tsv(os.path.join(v, "Processed data/Company profit/profit by company and year.tsv")):
        year = row["fiscal_year_end"][:4]
        by_year.setdefault(year, set()).add(row["company_number"])
    with open(os.path.join(arguments.out_folder, OUTPUTS["profit_years"]), "w", encoding="utf-8") as out:
        out.write("fiscal_year_end_year\tcompanies_with_profit\n")
        for year in sorted(by_year):
            out.write(f"{year}\t{len(by_year[year])}\n")

    # 3. Spot-check statuses by version and item.
    spot = os.path.join(v, "Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/answers")
    statuses = {}
    currency_not_usd = {}
    for row in features:
        if row["answered"] != "yes":
            continue
        version = row["producing_launch_version"] + " / effort " + row["producing_launch_effort"]
        with open(os.path.join(spot, f"{row['company']}.tsv"), encoding="utf-8") as handle:
            next(handle, None)
            for line in handle:
                cells = line.rstrip("\n").split("\t")
                if len(cells) < 2:
                    continue
                key = (version, cells[0].strip(), cells[1].strip())
                statuses[key] = statuses.get(key, 0) + 1
                if cells[1].strip() == "found" and len(cells) > 5 and cells[5].strip() not in ("", "USD"):
                    currency_not_usd[version] = currency_not_usd.get(version, 0) + 1
    with open(os.path.join(arguments.out_folder, OUTPUTS["statuses"]), "w", encoding="utf-8") as out:
        out.write("version\titem\tfound\tnot disclosed\tunclear\n")
        for version, item in sorted({(a, b) for a, b, _ in statuses}):
            out.write(f"{version}\t{item}\t" + "\t".join(str(statuses.get((version, item, s), 0)) for s in ("found", "not disclosed", "unclear")) + "\n")

    # 4. Text run by report form and filing year.
    forms = {}
    for row in features:
        if row["in_run"] != "yes":
            continue
        key = (row["text_form"], row["text_date_filed"][:4])
        forms[key] = forms.get(key, 0) + 1
    with open(os.path.join(arguments.out_folder, OUTPUTS["text_run"]), "w", encoding="utf-8") as out:
        out.write("form\tyear_filed\treports\n")
        for (form, year), n in sorted(forms.items()):
            out.write(f"{form}\t{year}\t{n}\n")

    print("group sizes | " + " | ".join(f"{g} | {group_sizes[g]}" for g in GROUPS))
    print(f"fiscal years (by year of the year end) with any profit value | {len(by_year)}")
    print("found answers with a currency other than USD, by version | " + " | ".join(f"{k} | {n}" for k, n in sorted(currency_not_usd.items())))
    print(f"companies in the ticker key | {len(in_key)}")


if __name__ == "__main__":
    main(sys.argv[1:])
