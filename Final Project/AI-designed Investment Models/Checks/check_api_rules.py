#!/usr/bin/env python3
"""Checks `API rules of the data sources.md`: its quotations, its citations in the form of the APA's seventh edition, and the counts it calls "observed".

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 18:47 (decision record, entry 452). It reads files and changes nothing. No request is made: a page of a provider cannot be read from here
(some of the pages are drawn by a script in the browser, and the download gate keeps no web page). What a provider's page said is therefore checked in two steps:

  step 1, by the AI in the app's browser, on the day the pages were read: for every page of QUOTATIONS a line of program in the page looked every quotation up in the page's text (the exact words) and gave yes or no.
          The answers are in `Checks/api rules, quotations looked up in the pages (2026-11-30).tsv`. The command `--print-browser-lines` prints the lines of program, so that the step can be done again on another day.
  step 2, by this program: every quotation of QUOTATIONS stands, word for word, in the rules file; every quotation has the answer yes in that table; and the rules file holds no quoted sentence of a provider that is not in QUOTATIONS
          (every text in straight quotation marks that is followed by a citation in the same paragraph, list item or table cell is compared with the list).

What else is checked:
  C1  every citation in the text is a link of the form [Author, date](address) or [Author, date, where](address); author and date match exactly one entry of the list of references; the address is that entry's address
  C2  every entry of the list is cited; the entries stand in the alphabetical order of their authors, and entries of one author by date, with the letters a, b, c for works without a date in the order of their titles
  C3  every entry has an author, a date in parentheses, a title in italics and an address; an entry without a date of its own says when it was retrieved; no entry ends with a period after its address
  C4  a block quotation and every quotation in the text is followed, in the same paragraph or list item, by a citation that names a section, a tab or a passage
  O   the counts that the rules file calls "observed" are computed again from the price files, the fetch log and the provider's list on disk (they need the downloaded data; with --no-data this part is skipped)

Run from the variant folder:  python -I -B Checks/check_api_rules.py [--no-data] [--print-browser-lines] [--plant-error NAME]
--plant-error NAME changes the text in memory to show that a check can fail (names: quotation, citation, order, count).
Bounds: the rules file and the table of answers are small; the price files are read one at a time. Output: labels and data only.
"""
from __future__ import annotations

import argparse
import calendar
import csv
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
RULES = PROJECT / "API rules of the data sources.md"
LOOKED_UP = PROJECT / "Checks" / "api rules, quotations looked up in the pages (2026-11-30).tsv"
DOWNLOADS = PROJECT / "Data downloads"
FETCH_LOG = PROJECT / "Processed data" / "Price collection" / "fetch log.tsv"

# address of the page -> the quotations of that page that the rules file uses. "after" names what has to be done in the page before the text is read (a tab that hides text until it is opened).
QUOTATIONS: dict[str, dict] = {
    "https://www.tiingo.com/documentation/general/overview": {"after": "", "quotations": [
        "is updated daily",
        "This token is used in place of your username & password throughout the API, so keep it safe like you would your password.",
        "Hourly Requests - Reset every hour.",
        "Daily Requests - Reset every day at midnight EST.",
        "Monthly Bandwidth - Reset the first of every month at midnight EST.",
        "We do not rate limit to minute or second, so you are free to make your requests as you desire.",
        "Tiingo's symbol format uses dashes (\"-\") instead of periods (\".\") to denote share classes.",
        "For Basic and Power accounts, data is for internal and personal use only. You may not redistribute the data in any form."]},
    "https://www.tiingo.com/documentation/general/connecting": {"after": "", "quotations": [
        "There are two (2) ways to pass your API token using the REST API.",
        "Pass the token directly within the request URL.",
        "Pass the token in your request headers."]},
    "https://www.tiingo.com/documentation/end-of-day": {"after": "every tab named Request is opened", "quotations": [
        "Sets the response format of the returned data. Acceptable values are \"csv\" and \"json\". Defaults to JSON.",
        "The dividend paid out on \"date\" (note that \"date\" will be the \"exDate\" for the dividend).",
        "The factor used to adjust prices when a company splits, reverse splits, or pays a distribution.",
        "Both raw prices and adjusted prices are available.",
        "This methodology incorporates both split and dividend adjustments.",
        "monthly: Values returned as monthly data, with days ending on the last standard business day (Mon-Fri) of each month.",
        "Note: ONLY DAILY takes into account holidays. All others use standard business days",
        "Similarly, if you provide an endDate, and it's midway through the period, we roll-forward the date to capture the whole period.",
        "The supported_tickers.zip file includes current coverage as well as symbol reservations that we have preserved as we expand our data and licensing access for end customers.",
        "Most US Equity prices are available at 5:30 PM EST, however exchanges may send corrections until 8 PM EST."]},
    "https://www.tiingo.com/about/pricing": {"after": "", "quotations": [
        "STARTER", "Unique Symbols per Month", "Max Requests Per Hour", "Max Requests Per Day", "Max Bandwidth Per Month", "Internal Use Only"]},
    "https://www.alphavantage.co/documentation/": {"after": "", "quotations": [
        "By default, state=active and the API will return a list of actively traded stocks and ETFs. Set state=delisted to query a list of delisted assets.",
        "Any YYYY-MM-DD date later than 2010-01-01 is supported.",
        "To ensure optimal API response time, this endpoint uses the CSV format which is more memory-efficient than JSON.",
        "By default, datatype=json. Strings json and csv are accepted with the following specifications: json returns the monthly time series in JSON format; csv returns the time series as a CSV (comma separated value) file.",
        "Required: apikey",
        "This API returns monthly adjusted time series (last trading day of each month, monthly open, monthly high, monthly low, monthly close, monthly adjusted close, monthly volume, monthly dividend) of the equity specified, covering 25+ years of historical data."]},
    "https://www.alphavantage.co/support/": {"after": "", "quotations": [
        "We are pleased to provide free stock API service covering the majority of our datasets for 25 API requests per day and unlimited API requests for verified open-source or educational projects.",
        "unlimited API requests for verified open-source or educational projects",
        "We adjust our open, high, low, close, and volume data by both splits and cash dividend events, which is considered an industry standard methodology.",
        "we ask that your language-specific library/wrapper preserves the content of our JSON/CSV responses in both success and error cases",
        "By acquiring and using an Alpha Vantage API key, you agree to our Terms of Service and Privacy Policy."]},
    "https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data": {"after": "", "quotations": [
        "Current max request rate: 10 requests/second.",
        "To ensure everyone has equitable access to SEC EDGAR content, please use efficient scripting. Download only what you need and please moderate requests to minimize server load.",
        "The SEC does not allow botnets or automated tools to crawl the site.",
        "Please declare your user agent in request headers:",
        "Sample Company Name AdminContact@<sample company domain>.com",
        "gzip, deflate",
        "www.sec.gov",
        "CIK numbers remain unique to the filer; they are not recycled."]},
    "https://www.sec.gov/search-filings/edgar-application-programming-interfaces": {"after": "", "quotations": [
        "Where the ########## is the entity’s 10-digit central index key (CIK), including leading zeros.",
        "These APIs do not require any authentication or API keys to access.",
        "Automated access must comply with SEC.gov’s Privacy and Security Policy, as described in the Developer FAQs.",
        "The most efficient means to fetch large amounts of API data is the bulk archive ZIP files, which are recompiled nightly.",
        "This ZIP file is updated and republished nightly at approximately 3:00 a.m. ET.",
        "The companyfacts.zip file contains all the data from the XBRL Frame API and the XBRL Company Facts API",
        "Use a non-custom taxonomy (e.g. us-gaap, ifrs-full, dei, or srt)",
        "Apply to the entire filing entity",
        "The period format is CY#### for annual data (duration 365 days +/- 30 days), CY####Q# for quarterly data (duration 91 days +/- 30 days), and CY####Q#I for instantaneous data."]},
    "https://docs.db.nomics.world/web-api/": {"after": "", "quotations": [
        "The Web API of DBnomics is hosted here: https://api.db.nomics.world/v22/.",
        "It is designed to query focused data, i.e. a subset of the data available on DBnomics, and not to download large datasets.",
        "It is recommended to add a cache layer to your application to avoid making too many requests to the Web API and to speed up data retrieval."]},
    "https://data.imf.org/en/Resource-Pages/IMF-API": {"after": "", "quotations": [
        "Our data are available through SDMX 2.1 and SDMX 3.0 APIs."]},
    "https://stats.bis.org/api-doc/v2/": {"after": "", "quotations": [
        "This service offers programmatic access to the BIS statistical data and metadata released to the public.",
        "Users should note that the BIS SDMX API data queries return data in SDMX 2.1 format.",
        "Terms of permitted use of BIS statistics"]},
}
# Texts in quotation marks that stand beside a citation and are not words of the cited page: names of sections, tabs and plans, words of the project's own files, and words the rules file says about a page.
NOT_QUOTATIONS_OF_A_PAGE = ("Starter", "Request", "Response", "per Month", "unique", "EST", "Note", "Information", "Error Message", "limit", "no such symbol", "as DBnomics holds it", "verified", "units", "NA", "9,799,892",
                            "Last Reviewed or Updated: Nov. 20, 2026", "Last Reviewed or Updated: April 8, 2025", "Africa Eastern and Southern", "Invalid API call. Please retry or visit the documentation", "Observed", "The program", "Not stated", "not read",
                            "Mozilla/5.0 (compatible; course-project download gate)", "Evaluation of AI-designed Investment Models")

ENTRY = re.compile(r"^- (?P<authors>.+?)\s\((?P<date>\d{4}|n\.d\.(?:-[a-z])?)(?:,\s*(?P<day>[A-Z][a-z]+\.?(?:\s\d{1,2})?))?\)\.\s\*(?P<title>[^*]+)\*(?P<rest>.*)\[(?P<shown>https?://[^\]]+)\]\((?P<address>https?://[^)\s]+)\)$")
CITATION = re.compile(r"\[(?P<authors>[^\]\[,]+(?:,\s(?!n\.d\.|\d{4})[^\]\[,]+)*),\s(?P<date>\d{4}|n\.d\.(?:-[a-z])?)(?:,\s*(?P<where>[^\]]+))?\]\((?P<address>https?://[^)\s]+)\)")


def last_weekday(year: int, month: int) -> dt.date:
    day = dt.date(year, month, calendar.monthrange(year, month)[1])
    while day.weekday() > 4:
        day -= dt.timedelta(days=1)
    return day


def observed_counts() -> dict[str, int]:
    """The counts the rules file calls observed, computed again from the files on disk."""
    counts: Counter = Counter()
    for provider, date_name, header in (("Tiingo", "date", "date,close,high,low,open,volume,adjClose,adjHigh,adjLow,adjOpen,adjVolume,divCash,splitFactor"), ("Alpha Vantage", "timestamp", "timestamp,open,high,low,close,adjusted close,volume,dividend amount")):
        for path in sorted((DOWNLOADS / provider).glob("monthly prices *.csv")):
            counts[f"{provider}: files"] += 1
            text = path.read_text(encoding="utf-8", errors="replace")
            if text.strip() == "[]":
                counts[f"{provider}: files that are the two characters []"] += 1
            if not text.startswith(header):
                continue
            counts[f"{provider}: files with the known first line"] += 1
            days = [dt.date.fromisoformat(row[date_name][:10]) for row in csv.DictReader(text.splitlines())]
            counts[f"{provider}: files whose dates go {'upward' if days == sorted(days) else 'downward' if days == sorted(days, reverse=True) else 'neither way'}"] += 1
            fetched = re.search(r"(?:to|fetched) (\d{4}-\d{2}-\d{2})", path.name)
            if fetched and max(days) > dt.date.fromisoformat(fetched.group(1)):
                counts[f"{provider}: files whose last row is dated after the day of the request"] += 1
            newest = max(days)
            for day in days:
                counts[f"{provider}: rows"] += 1
                if day == last_weekday(day.year, day.month):
                    counts[f"{provider}: rows dated on the last Monday-to-Friday day of their month"] += 1
                elif day == newest:
                    counts[f"{provider}: rows dated otherwise that are the newest row of their file"] += 1
                else:
                    counts[f"{provider}: rows dated otherwise in an earlier month"] += 1
    with open(FETCH_LOG, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            counts["fetch log: requests"] += 1
            counts[f"fetch log: outcome {row['outcome']}"] += 1
    with open(DOWNLOADS / "Tiingo" / "supported_tickers.zip (unpacked)" / "supported_tickers.csv", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        counts["list of symbols: first line is ticker,exchange,assetType,priceCurrency,startDate,endDate"] += next(reader) == ["ticker", "exchange", "assetType", "priceCurrency", "startDate", "endDate"]
        symbols = set()
        for row in reader:
            counts["list of symbols: rows"] += 1
            symbols.add(row[0])
        counts["list of symbols: different symbols"] = len(symbols)
    return dict(counts)


# what the rules file states -> the count it must equal
STATED = (("in 498 of 500 files on disk", ("Tiingo: files with the known first line", 498), ("Tiingo: files", 500)),
          ("all 88,780 rows of the 498 files", ("Tiingo: rows", 88780), ("Tiingo: rows dated on the last Monday-to-Friday day of their month", 88780)),
          ("in 73 of the 498 files the last row is dated after the day of the request", ("Tiingo: files whose last row is dated after the day of the request", 73)),
          ("Observed twice (symbols FNGR and LFC", ("Tiingo: files that are the two characters []", 2)),
          ("Observed in 49 files", ("Alpha Vantage: files with the known first line", 49), ("Alpha Vantage: files whose dates go downward", 49)),
          ("7,877 of 8,122 rows", ("Alpha Vantage: rows dated on the last Monday-to-Friday day of their month", 7877), ("Alpha Vantage: rows", 8122)),
          ("196 are dated earlier in a finished month", ("Alpha Vantage: rows dated otherwise in an earlier month", 196)),
          ("49 are the first row of a file", ("Alpha Vantage: rows dated otherwise that are the newest row of their file", 49)),
          ("543 requests in the log, none refused", ("fetch log: requests", 543), ("fetch log: outcome limit", 0), ("fetch log: outcome failed", 0)),
          ("109,422 rows for 107,002 symbols", ("list of symbols: rows", 109422), ("list of symbols: different symbols", 107002)),
          ("`ticker,exchange,assetType,priceCurrency,startDate,endDate`", ("list of symbols: first line is ticker,exchange,assetType,priceCurrency,startDate,endDate", 1)))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--no-data", action="store_true", help="skip the counts that need the downloaded data")
    parser.add_argument("--print-browser-lines", action="store_true", help="print, for every page, the line of program that looks its quotations up in the page's text")
    parser.add_argument("--plant-error", choices=("quotation", "citation", "order", "count"))
    arguments = parser.parse_args(argv)
    if arguments.print_browser_lines:
        for address, page in QUOTATIONS.items():
            click = "Array.from(document.querySelectorAll('a, button, li, div')).filter(e => e.children.length === 0 && e.innerText && e.innerText.trim() === 'Request').forEach(e => e.click()); await new Promise(r => setTimeout(r, 800)); " if page["after"] else ""
            print(f"page | {address}")
            print(f"line | {click}const t = document.body.innerText; ({json.dumps(page['quotations'], ensure_ascii=False)}).map(q => [q.slice(0, 60), t.includes(q)])")
        return 0

    text = RULES.read_text(encoding="utf-8")
    if arguments.plant_error == "quotation":
        text = text.replace("Reset every day at midnight EST.", "Reset every day at midnight PST.")
    if arguments.plant_error == "citation":
        text = text.replace("[Tiingo, n.d.-d](https://www.tiingo.com/about/pricing)", "[Tiingo, n.d.-e](https://www.tiingo.com/about/pricing)", 1)
    if arguments.plant_error == "order":
        text = text.replace("- DBnomics. (n.d.). *Web API*.", "- Zebra. (n.d.). *Web API*.")
    failures = 0

    def report(label: str, ok: bool, detail: str = "") -> None:
        nonlocal failures
        failures += not ok
        print(f"{'ok  ' if ok else 'FAIL'} | {label}" + (f" | {detail}" if detail else ""))

    body, _, reference_part = text.partition("\n## References\n")
    entries = [match for line in reference_part.splitlines() if (match := ENTRY.match(line.strip()))]
    entry_lines = [line for line in reference_part.splitlines() if line.startswith("- ")]
    report("C3 every line of the list of references has the form Author. (date). *Title*. ... [address](address)", len(entries) == len(entry_lines) and len(entries) > 0, f"lines {len(entry_lines)}, of the form {len(entries)}")
    report("C3 the address shown is the address linked, in every entry", all(entry["shown"] == entry["address"] for entry in entries))
    report("C3 an entry without a date of its own says when it was retrieved", all(("Retrieved " in entry["rest"]) == entry["date"].startswith("n.d.") for entry in entries), "; ".join(f"{entry['authors']} {entry['date']}" for entry in entries if ("Retrieved " in entry["rest"]) != entry["date"].startswith("n.d.")))
    keys = [(entry["authors"].rstrip("."), entry["date"]) for entry in entries]
    report("C2 no two entries have the same author and date", len(set(keys)) == len(keys))
    order = [(entry["authors"].rstrip(".").lower(), (entry["date"].startswith("n.d."), entry["date"]), entry["title"].lower()) for entry in entries]
    report("C2 the entries stand in the order of their authors, and those of one author by date (works without a date first, by their letters)", order == sorted(order, key=lambda item: (item[0], not item[1][0], item[1][1])), "")
    by_author: dict[str, list] = {}
    for entry in entries:
        by_author.setdefault(entry["authors"], []).append(entry)
    letters_ok = True
    for author, group in by_author.items():
        undated = [entry for entry in group if entry["date"].startswith("n.d.")]
        if len(undated) > 1:
            titles = [entry["title"].lower() for entry in undated]
            letters_ok &= titles == sorted(titles) and [entry["date"] for entry in undated] == [f"n.d.-{chr(97 + index)}" for index in range(len(undated))]
        elif undated:
            letters_ok &= undated[0]["date"] == "n.d."
    report("C2 works of one author without a date carry the letters a, b, c in the order of their titles; a single one carries none", letters_ok)

    citations = list(CITATION.finditer(body))
    address_of = {key: entry["address"] for key, entry in zip(keys, entries)}
    unmatched = [match.group(0)[:70] for match in citations if (match["authors"], match["date"]) not in address_of]
    report("C1 every citation in the text matches exactly one entry of the list by author and date", not unmatched and len(citations) > 0, f"citations {len(citations)}" + (f"; without an entry: {unmatched[:3]}" if unmatched else ""))
    wrong_address = [match.group(0)[:70] for match in citations if address_of.get((match["authors"], match["date"])) not in (None, match["address"])]
    report("C1 every citation links to the address of its entry", not wrong_address, "; ".join(wrong_address[:3]))
    cited = {(match["authors"], match["date"]) for match in citations}
    report("C2 every entry of the list is cited in the text", all(key in cited for key in keys), "; ".join(f"{author} {date}" for author, date in keys if (author, date) not in cited))
    bare = re.findall(r"(?<!\]\()(?<!\[)https?://(?:www\.)?(?:tiingo|alphavantage|sec\.gov/search)[^\s)`|]*", body)
    print(f"info | addresses of provider pages that stand in the file without a citation: {len(bare)} (the table of section 13 lists every page read by its address)")

    all_quotations = [(address, quotation) for address, page in QUOTATIONS.items() for quotation in page["quotations"]]
    missing = [quotation[:60] for _address, quotation in all_quotations if quotation not in text]
    report("Q every quotation of the list stands word for word in the rules file", not missing, f"quotations {len(all_quotations)}" + (f"; missing: {missing[:4]}" if missing else ""))
    looked_up = {}
    if LOOKED_UP.is_file():
        with open(LOOKED_UP, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                looked_up[(row["address"], row["quotation"])] = row["stands_in_the_text_of_the_page"]
    not_found = [quotation[:60] for address, quotation in all_quotations if looked_up.get((address, quotation)) != "yes"]
    report("Q every quotation of the list was found in the text of its page when the AI looked it up in the browser", not not_found, f"answers in the table {len(looked_up)}" + (f"; without the answer yes: {not_found[:4]}" if not_found else ""))

    known = {quotation for _address, quotation in all_quotations}
    unknown, without_place = [], []
    blocks = re.split(r"\n\s*\n|\n(?=- |\| )", body)
    for position, block in enumerate(blocks):
        found = list(CITATION.finditer(block))
        nearby = found or (list(CITATION.finditer(blocks[position - 1])) if position and block.lstrip().startswith(">") else [])
        if not nearby:
            continue
        places = " ".join(match["where"] or "" for match in found)   # the words with which the citations of this block say where in the page a quotation stands: names of sections and tabs, not quotations
        for quoted in re.findall(r'"((?:[^"\n]|"(?=[\w.\-]))+?)"(?![\w])', block):
            cleaned = quoted.strip()
            if len(cleaned) < 25 or cleaned in NOT_QUOTATIONS_OF_A_PAGE or f'"{cleaned}"' in places:
                continue
            if not any(cleaned in quotation or quotation in cleaned for quotation in known):
                unknown.append(cleaned[:70])
        if any(len(quoted) >= 25 for quoted in re.findall(r'"([^"\n]{25,})"', block)) and not any(match["where"] for match in nearby):
            without_place.append(block.strip()[:70])
    report("Q the rules file holds no quoted sentence beside a citation that is not in the list of quotations", not unknown, "; ".join(unknown[:4]))
    report("C4 a quotation is followed by a citation that says where in the page it stands", not without_place, "; ".join(without_place[:3]))

    if arguments.no_data:
        print("skip | O the observed counts were not computed again (--no-data)")
    else:
        counts = observed_counts()
        if arguments.plant_error == "count":
            counts["Tiingo: files whose last row is dated after the day of the request"] += 1
        for stated, *pairs in STATED:
            ok = stated in text and all(counts.get(label, 0) == value for label, value in pairs)
            report(f"O the rules file states \"{stated}\"", ok, "; ".join(f"{label}: {counts.get(label, 0)}" for label, _value in pairs) + ("" if stated in text else "; THE WORDS ARE NOT IN THE FILE"))
    print(f"total | failed {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
