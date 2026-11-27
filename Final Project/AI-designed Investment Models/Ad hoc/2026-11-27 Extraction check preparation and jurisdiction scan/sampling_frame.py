"""The frame for a correctness check of the extracted values: one row per extracted value, with the features that may
change the quality of an extraction, and counts per stratum.

Written by the AI (Claude Opus 5.5) on 2026-11-27 for the student's order to develop a method that samples companies from
strata organised by features that may affect extraction quality. It builds the frame only; it draws no sample (the seed
text and the design are the student's to decide).

Products (one row per extracted value):
  tagged_profit       Processed data/Company profit/profit by company and year.tsv: profit per company and fiscal year,
                      read from tagged facts by a cascade of nine methods (column "method")
  program_accepted    .../spot checks/accepted values.tsv and settled by identity.tsv: values from report text that the
                      programs accepted without an agent (agreement of methods; identity rule)
  agent_spot_check    .../spot checks/answers/<company>.tsv: one line per item read by a Sonnet agent
  pattern_reader      Processed data/Values from report text/chosen values.tsv: the pattern reader's picks (first product
                      of the text path; whether it is still in use is not decided here)

Reads the files above and <this folder>/company features.tsv. Writes, into --out-folder:
  "sampling frame - units.tsv"          one row per extracted value
  "sampling frame - strata counts.tsv"  counts per product and stratum for the stratum definitions in STRATA
Refuses to replace either unless --overwrite is given. Prints "label | number" lines.

Size buckets of a report text (bytes of the report as fetched): small < 300,000; medium 300,000 to 999,999; large >= 1,000,000.
The cut points are the AI's choice.
"""

import argparse
import csv
import os
import sys

csv.field_size_limit(10_000_000)

STRATA = {
    "product x version_or_method": ("product", "version_or_method"),
    "product x item": ("product", "item"),
    "product x status": ("product", "status"),
    "product x currency_group": ("product", "currency_group"),
    "product x report_form": ("product", "report_form"),
    "product x size_bucket": ("product", "size_bucket"),
    "product x country_group": ("product", "country_group"),
    "product x side": ("product", "side"),
    "product x period_bucket": ("product", "period_bucket"),
    "agent: version x item x status": ("product", "version_or_method", "item", "status"),
    "proposed: product x version_or_method x item_group x country_group": ("product", "version_or_method", "item_group", "country_group"),
}
ITEM_GROUPS = {
    "total_assets": "balance totals", "total_liabilities_and_equity": "balance totals", "equity": "balance totals",
    "physical_assets": "physical assets and capital expenditure", "capital_expenditure": "physical assets and capital expenditure",
    "net_income": "profit and cash", "cash_from_operations": "profit and cash", "profit": "profit and cash",
    "revenue": "revenue and interest", "interest_or_investment_income": "revenue and interest",
}


def read_tsv(path):
    """Return the rows of a tab-separated file with a header as a list of dicts."""
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def size_bucket(text):
    """Return the size bucket of a report from its byte count as text."""
    if not text:
        return "(unknown)"
    size = int(float(text))
    if size < 300_000:
        return "small"
    if size < 1_000_000:
        return "medium"
    return "large"


def period_bucket(year_text):
    """Return a bucket for a four-digit year (or '' when unknown)."""
    if not year_text or not year_text[:4].isdigit():
        return "(unknown)"
    year = int(year_text[:4])
    if year <= 2009:
        return "before 2010"
    if year <= 2011:
        return "2010-2011"
    if year <= 2015:
        return "2012-2015"
    if year <= 2020:
        return "2016-2020"
    return "2021-2026"


def country_group(feature_row):
    """Return 'United States', 'other country' or 'unknown' from the company list or the cover page."""
    country = feature_row.get("country_in_company_list") or feature_row.get("country_on_cover_page")
    if not country:
        return "unknown"
    return "United States" if country == "US" else "other country"


def agent_version(feature_row):
    """Return the spot-check version label with the effort: v1, v2, v3a, v3b.

    v3a and v3b use the same task file and effort; they differ in the wording of the prompt. v3a: lines 239 to 878
    (lines 239 to 874 "Your company number N is <company>", lines 875 to 878 "Your company number <line> is <company>");
    v3b: lines 879 on ("... (use <company> wherever the task file says N)"). Found from the prompt templates in
    "agent launches from transcripts.tsv"."""
    version = feature_row["producing_launch_version"]
    effort = feature_row["producing_launch_effort"]
    if version.startswith("v3"):
        label = "v3a" if int(feature_row["spot_check_line"]) < 879 else "v3b"
    else:
        label = version.split(" ")[0]
    return f"{label} effort {effort}"


def base(feature_row):
    """Return the company-level stratum fields of one company."""
    return {
        "company": feature_row["company"], "side": feature_row["side"], "country_group": country_group(feature_row),
        "industry_division": feature_row["industry_division"] or "(none)",
        "report_form": feature_row["text_form"] or "(none)", "size_bucket": size_bucket(feature_row["text_bytes"]),
    }


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--variant", required=True)
    parser.add_argument("--here", required=True)
    parser.add_argument("--out-folder", required=True)
    parser.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args(argv)
    units_path = os.path.join(arguments.out_folder, "sampling frame - units.tsv")
    strata_path = os.path.join(arguments.out_folder, "sampling frame - strata counts.tsv")
    for path in (units_path, strata_path):
        if os.path.exists(path) and not arguments.overwrite:
            sys.exit(f"refused: {path} exists; give --overwrite to replace it")
    v = arguments.variant
    spot = os.path.join(v, "Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks")
    features = {row["company"]: row for row in read_tsv(os.path.join(arguments.here, "company features.tsv"))}

    units = []
    # tagged_profit
    for row in read_tsv(os.path.join(v, "Processed data/Company profit/profit by company and year.tsv")):
        f = features.get(row["company_number"], {})
        unit = base(f) if f else {"company": row["company_number"], "side": "", "country_group": "unknown", "industry_division": "", "report_form": "", "size_bucket": "(unknown)"}
        unit.update({"product": "tagged_profit", "item": "profit", "version_or_method": row["method"], "status": "found",
                     "currency_group": "USD" if row["unit"] == "USD" else ("other" if row["unit"] else "(unknown)"),
                     "report_form": row["form"] or unit["report_form"], "period_bucket": period_bucket(row["fiscal_year_end"]),
                     "unit_id": f"tagged_profit|{row['company_number']}|{row['fiscal_year_end']}|{row['form']}|{row['date_filed']}"})
        units.append(unit)
    # program_accepted
    for name, label in (("accepted values.tsv", "agreement of methods"), ("settled by identity.tsv", "identity rule")):
        for row in read_tsv(os.path.join(spot, name)):
            f = features.get(row["cik"], {})
            unit = base(f)
            unit.update({"product": "program_accepted", "item": row["item"], "version_or_method": label, "status": "found",
                         "currency_group": "(not read)", "period_bucket": period_bucket(row["year"]),
                         "unit_id": f"program_accepted|{row['cik']}|{row['item']}|{label}"})
            units.append(unit)
    # agent_spot_check
    for company, f in features.items():
        if f["answered"] != "yes":
            continue
        with open(os.path.join(spot, "answers", f"{company}.tsv"), encoding="utf-8") as handle:
            next(handle, None)
            for line in handle:
                cells = line.rstrip("\n").split("\t")
                if len(cells) < 2 or not cells[0].strip():
                    continue
                unit = base(f)
                currency = cells[5].strip() if len(cells) > 5 else ""
                unit.update({"product": "agent_spot_check", "item": cells[0].strip(), "version_or_method": agent_version(f),
                             "status": cells[1].strip(),
                             "currency_group": "USD" if currency == "USD" else ("(none)" if currency in ("", "unclear") else "other"),
                             "period_bucket": period_bucket(cells[6].strip() if len(cells) > 6 else ""),
                             "unit_id": f"agent_spot_check|{company}|{cells[0].strip()}"})
                units.append(unit)
    # pattern_reader
    for row in read_tsv(os.path.join(v, "Processed data/Values from report text/chosen values.tsv")):
        f = features.get(row["cik"], {})
        unit = base(f)
        unit.update({"product": "pattern_reader", "item": row["item"], "version_or_method": row["how_chosen"] or "(none)",
                     "status": "found" if row["value_in_units"] else "nothing picked",
                     "currency_group": "USD" if not row["currency_note"] else "note: " + row["currency_note"][:20],
                     "period_bucket": period_bucket(row["year_of_the_column"]), "unit_id": f"pattern_reader|{row['cik']}|{row['item']}"})
        units.append(unit)

    for unit in units:
        unit["item_group"] = ITEM_GROUPS.get(unit["item"], "other items")
    columns = ["unit_id", "product", "company", "item", "item_group", "version_or_method", "status", "currency_group",
               "report_form", "size_bucket", "country_group", "industry_division", "side", "period_bucket"]
    with open(units_path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(units)
    with open(strata_path, "w", encoding="utf-8") as out:
        out.write("strata\tstratum\tunits\tcompanies\n")
        for title, fields in STRATA.items():
            cells = {}
            for unit in units:
                key = " | ".join(unit[field] for field in fields)
                entry = cells.setdefault(key, [0, set()])
                entry[0] += 1
                entry[1].add(unit["company"])
            for key in sorted(cells):
                out.write(f"{title}\t{key}\t{cells[key][0]}\t{len(cells[key][1])}\n")
    by_product = {}
    for unit in units:
        by_product.setdefault(unit["product"], [0, set()])
        by_product[unit["product"]][0] += 1
        by_product[unit["product"]][1].add(unit["company"])
    for product, (n, companies) in sorted(by_product.items()):
        print(f"{product} | units | {n} | companies | {len(companies)}")


if __name__ == "__main__":
    main(sys.argv[1:])
