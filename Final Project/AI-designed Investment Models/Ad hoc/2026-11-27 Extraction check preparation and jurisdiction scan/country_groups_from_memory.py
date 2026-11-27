"""Count companies by groups of address countries that the AI names FROM MEMORY (not read at a source on 2026-11-27).

Written by the AI (Claude Opus 5.5) on 2026-11-27 for the student's question which jurisdictions plausibly have publicly
accessible economic data beyond what is on disk. The groups below are the AI's memory (evidence mark M of the project):
OECD members, the OECD's "key partners", the European Union, and places whose companies are commonly registered there
while their business is elsewhere. Nothing here was checked at a source; a later check is the student's to order.

Reads <this folder>/company features.tsv. Writes nothing. Prints "label | number" lines.
"""

import csv
import sys

OECD_MEMBERS_M = {
    "AU", "AT", "BE", "CA", "CL", "CO", "CR", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IS", "IE", "IL", "IT", "JP",
    "KR", "LV", "LT", "LU", "MX", "NL", "NZ", "NO", "PL", "PT", "SK", "SI", "ES", "SE", "CH", "TR", "GB", "US",
}
OECD_KEY_PARTNERS_M = {"BR", "CN", "IN", "ID", "ZA"}
EUROPEAN_UNION_M = {
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
    "PL", "PT", "RO", "SK", "SI", "ES", "SE",
}
REGISTRATION_PLACES_M = {"KY", "BM", "VG", "JE", "GG", "IM", "BS", "MH", "PA", "CW", "AN", "MU", "SC", "BZ", "GI", "LI", "MC"}


def group_of(code):
    """Return the first group (in a fixed order) that holds the country code."""
    if not code:
        return "no country known"
    if code == "US":
        return "United States"
    if code in OECD_MEMBERS_M:
        return "other OECD member (M)"
    if code in OECD_KEY_PARTNERS_M:
        return "OECD key partner (M)"
    if code in EUROPEAN_UNION_M:
        return "other European Union member (M)"
    if code in REGISTRATION_PLACES_M:
        return "place of registration of companies doing business elsewhere (M)"
    if code == "HK":
        return "Hong Kong"
    if code == "TW":
        return "Taiwan"
    return "other country"


def main(argv):
    path = argv[0] if argv else "company features.tsv"
    groups = ("all", "text_run", "answered")
    counts = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            code = row["country_in_company_list"] or row["country_on_cover_page"]
            group = group_of(code)
            member = {"all": True, "text_run": row["in_run"] == "yes", "answered": row["answered"] == "yes"}
            for g in groups:
                if member[g]:
                    counts[(group, g)] = counts.get((group, g), 0) + 1
    names = sorted({k[0] for k in counts}, key=lambda name: -counts.get((name, "all"), 0))
    for name in names:
        print(f"{name} | " + " | ".join(f"{g} | {counts.get((name, g), 0)}" for g in groups))


if __name__ == "__main__":
    main(sys.argv[1:])
