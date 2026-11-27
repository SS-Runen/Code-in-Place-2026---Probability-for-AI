"""Count, in one SEC "Financial Statement and Notes" file, the filings that report revenue split by geography,
and how the regions are named.

One-off script of the AI (decision record, entry 88). It reads members of the ZIP file as streams, line by line,
without unpacking anything to disk, and changes nothing. Output: labels and data only.

Run:  python -I -B count_revenue_by_geography.py --archive "<project>/Data downloads/SEC notes data sets/2026_04_notes.zip"
"""
import argparse
import collections
import io
import zipfile

REVENUE_TAGS = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet")
ANNUAL_FORMS = ("10-K", "20-F", "40-F")
MAX_LINES = 20_000_000
MAX_GEOGRAPHY_HASHES = 3_000_000


def lines_of(archive: zipfile.ZipFile, member: str):
    """Yield the fields of each line of a tab-separated member, after the header; the header is yielded first."""
    with archive.open(member) as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="")
        for number, line in enumerate(text):
            if number > MAX_LINES:
                raise ValueError(f"{member} has more lines than the limit")
            yield line.rstrip("\r\n").split("\t")


def is_country_code(member: str) -> bool:
    return len(member) == 2 and member.isalpha() and member.isupper()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--archive", required=True)
    arguments = parser.parse_args()
    archive = zipfile.ZipFile(arguments.archive)

    axis_counts = collections.Counter()
    geography_only: dict[str, str] = {}
    rows = lines_of(archive, "dim.tsv")
    next(rows)
    for fields in rows:
        if len(fields) < 2 or not fields[1]:
            continue
        pairs = [pair.split("=", 1) for pair in fields[1].split(";") if "=" in pair]
        for axis, _member in pairs:
            if "eograph" in axis:
                axis_counts[axis] += 1
        if len(pairs) == 1 and "eograph" in pairs[0][0] and len(geography_only) < MAX_GEOGRAPHY_HASHES:
            geography_only[fields[0]] = pairs[0][1]
    print(f"axis names that contain 'eograph', with the number of dimension rows | {dict(axis_counts.most_common(6))}")
    print(f"dimension rows that are a split by geography alone | {len(geography_only)}")

    form_of: dict[str, str] = {}
    country_of: dict[str, str] = {}
    rows = lines_of(archive, "sub.tsv")
    header = next(rows)
    position = {name: index for index, name in enumerate(header)}
    for fields in rows:
        form_of[fields[position["adsh"]]] = fields[position["form"]]
        country_of[fields[position["adsh"]]] = fields[position["countryba"]]
    annual = {adsh for adsh, form in form_of.items() if form in ANNUAL_FORMS}
    print(f"filings in the file | {len(form_of)} | by form | {dict(collections.Counter(form_of.values()).most_common(8))}")

    with_revenue: set[str] = set()
    members_of: dict[str, set[str]] = collections.defaultdict(set)
    rows = lines_of(archive, "num.tsv")
    header = next(rows)
    position = {name: index for index, name in enumerate(header)}
    for fields in rows:
        if fields[position["tag"]] not in REVENUE_TAGS:
            continue
        adsh = fields[position["adsh"]]
        if adsh not in annual:
            continue
        with_revenue.add(adsh)
        member = geography_only.get(fields[position["dimh"]])
        if member is not None:
            members_of[adsh].add(member)
    with_geography = {adsh for adsh, members in members_of.items() if members}
    print(f"annual filings (10-K, 20-F, 40-F) | {len(annual)} | with a revenue fact under one of four tags | {len(with_revenue)} | with revenue split by geography alone | {len(with_geography)}")
    for form in ANNUAL_FORMS:
        base = {adsh for adsh in with_revenue if form_of[adsh] == form}
        print(f"form {form} | with revenue | {len(base)} | with revenue by geography | {len(base & with_geography)}")
    abroad = {adsh for adsh in with_revenue if country_of.get(adsh) not in ("US", "")}
    print(f"annual filings of filers with a business address outside the U.S. | with revenue | {len(abroad)} | with revenue by geography | {len(abroad & with_geography)}")

    member_filings = collections.Counter()
    only_countries = any_country = us_member = 0
    numbers_of_members = collections.Counter()
    for adsh in with_geography:
        members = members_of[adsh]
        for member in members:
            member_filings[member] += 1
        codes = [member for member in members if is_country_code(member)]
        only_countries += len(codes) == len(members)
        any_country += bool(codes)
        us_member += "US" in members
        numbers_of_members[min(len(members), 10)] += 1
    print(f"filings with revenue by geography | {len(with_geography)} | all regions are two-letter country codes | {only_countries} | at least one is | {any_country} | 'US' is one of the regions | {us_member}")
    print(f"distinct region names | {len(member_filings)} | used by one filing only | {sum(1 for count in member_filings.values() if count == 1)}")
    print(f"filings by number of regions (10 = ten or more) | {dict(sorted(numbers_of_members.items()))}")
    print(f"the 30 most used region names, with filings | {member_filings.most_common(30)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
