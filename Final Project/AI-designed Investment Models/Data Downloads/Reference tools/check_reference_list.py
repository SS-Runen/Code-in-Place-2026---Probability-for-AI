"""Checks, by fixed steps, a Markdown file that cites sources in APA (7th edition) author-date form and lists them under one heading: that citations and entries match both ways, that entries stand in order, and that addresses and identifiers have the right form.

Written by the AI (Claude Fable 5.2) on 2026-12-07. Matching citations with entries and comparing the order of lines are rote steps, so a program does them. The program writes no file and sends no request: it does not check that an address exists or that a source says what the text claims.

What it reads:
- the entries: the lines that start with "- " under the heading named by --list-heading (default "Reference list"), up to the next heading of the same or a higher level. An entry has the form `Authors. (Date). Rest`, where Date is a year with an optional letter ("2026a"), "n.d." with an optional letter ("n.d.-a"), or "in press", optionally followed by a month or a month and a day ("2026, June", "2026a, September 22");
- the citations: every link of the form `[Authors, Date](address)` or `[Authors, Date, locator](address)` outside the list, outside fenced code and outside text between backticks.

Findings it prints, one line each, as `finding <tab> criterion <tab> line N <tab> detail`:
- entry_form: a line of the list that does not have the form above;
- entry_final_address: an entry whose address is followed by a period or by other text, or that has an address not at its end;
- retrieval_date_form: the word "Retrieved" not in the form "Retrieved Month D, YYYY, from <address>";
- identifier_form: a DOI not written as https://doi.org/10.NNNN/..., or an arXiv DOI whose number does not fit arXiv's scheme (YYMM, then 4 digits up to 2014-12 and 5 digits from 2015-01);
- order: an entry that stands before one it should follow. Order used: the author element letter by letter (a leading "The " left out; spaces and commas before letters), then "n.d." before years, earlier years first, then the letter after the year; with the same author and year, entries with only a year before entries with a month, these by date, and equal dates by title (a leading "A", "An" or "The" left out);
- same_author_and_date: two entries with the same author element and the same date including its letter;
- citation_resolves: a citation that matches no entry, or more than one. A citation matches an entry of the same date when its author text equals the entry's author element; or is the first family name followed by "et al." and the entry has three or more authors; or is "First & Second" and the entry has exactly these two authors; or is one family name and the entry has exactly this one author;
- citation_links_to_its_entry: a citation whose address differs from the final address of its entry (a part after "#" is left out of the comparison);
- entry_is_cited: an entry that no citation matches;
- citation_without_link: text of the form "(Authors, Date)" outside the list that is not a link.

Usage:

    python -I -B check_reference_list.py <file.md> [--list-heading "Reference list"] [--print-addresses]
        --print-addresses: also prints every distinct address (http or https) of the file outside code, without the part after "#", with the number of times it stands.

Exit code 0: no finding. 1: at least one finding. 2: stopped (the file is larger than MOST_BYTES_READ, or the heading was not found).

Printed output: finding lines, then address lines when asked, then lines with counts (one for every criterion, also when it is 0).

Memory: one file of at most MOST_BYTES_READ bytes is read whole.
"""
import argparse
import re
import sys
from pathlib import Path

MOST_BYTES_READ = 5_000_000
CRITERIA = ("entry_form", "entry_final_address", "retrieval_date_form", "identifier_form", "order", "same_author_and_date", "citation_resolves", "citation_links_to_its_entry", "entry_is_cited", "citation_without_link")
DATE = r"\d{4}[a-z]?|n\.d\.(?:-[a-z])?|in press"
ENTRY_PATTERN = re.compile(r"^(?P<authors>.+?)\s\((?P<date>" + DATE + r")(?:,\s*(?P<month>[A-Z][a-z]+)\.?(?:\s(?P<day>\d{1,2}))?)?\)\.\s(?P<rest>.+)$")
LINK_CITATION_PATTERN = re.compile(r"\[(?P<authors>[^\]\[]+?),\s*(?P<date>" + DATE + r")(?:,\s*(?P<locator>[^\]]+))?\]\((?P<address>[^)\s]+)\)")
PLAIN_CITATION_PATTERN = re.compile(r"(?<!\])\((?:(?:see|e\.g\.,|cf\.)\s+)?(?P<authors>[A-Z][^()\[\]]*?),\s*(?P<date>" + DATE + r")(?:,\s*[^()]+)?\)")
ADDRESS_PATTERN = re.compile(r"https?://[^\s<>()\[\]]+")
HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
RETRIEVAL_PATTERN = re.compile(r"Retrieved (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}, from https?://\S+$")
DOI_PATTERN = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$")
ARXIV_DOI_PATTERN = re.compile(r"^10\.48550/arxiv\.(.+)$", re.IGNORECASE)
MONTHS = {name: number for number, name in enumerate(("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"), start=1)}
MONTHS.update({name[:3]: number for name, number in list(MONTHS.items())})


def without_code(lines):
    """Returns the lines with fenced code blocks emptied and the text between backticks removed. The number of lines stays the same. Pure function."""
    cleaned = []
    inside_fence = False
    for line in lines:
        if line.lstrip().startswith("```"):
            inside_fence = not inside_fence
            cleaned.append("")
            continue
        cleaned.append("" if inside_fence else re.sub(r"`[^`]*`", "", line))
    return cleaned


def list_section(lines, heading_text):
    """Returns (first_index, end_index) of the lines under the heading with this text (compared without regard to case), end not included, or None when no such heading exists. Pure function."""
    for index, line in enumerate(lines):
        match = HEADING_PATTERN.match(line)
        if match and match.group(2).lower() == heading_text.lower():
            level = len(match.group(1))
            end = len(lines)
            for later in range(index + 1, len(lines)):
                later_match = HEADING_PATTERN.match(lines[later])
                if later_match and len(later_match.group(1)) <= level:
                    end = later
                    break
            return index + 1, end
    return None


def count_of_authors(authors):
    """Returns the number of authors in an author element such as "Aa, B., & Cc, D." (2) or "Center for X & Scale Y" (2) or "Some Group" (1). An element with an ellipsis counts the names written. Pure function."""
    text = authors.replace(". . .", " ").replace("…", " ")
    parts = re.split(r"(?<=\.),\s+(?:&\s+)?|,?\s+&\s+", text)
    return len([part for part in parts if part.strip(" ,.")])


def entry_matches_citation(entry_authors, citation_authors):
    """Says whether the author text of a citation names the author element of an entry, by the rules in the description of the program. Pure function."""
    cited = citation_authors.strip()
    if entry_authors.rstrip(".") == cited.rstrip("."):
        return True
    count = count_of_authors(entry_authors)
    if cited.endswith(" et al."):
        return count >= 3 and entry_authors.startswith(cited[: -len(" et al.")] + ",")
    if " & " in cited:
        first, second = cited.split(" & ", 1)
        return count == 2 and entry_authors.startswith(first + ",") and re.search(r"&\s+" + re.escape(second) + ",", entry_authors) is not None
    return count == 1 and entry_authors.startswith(cited + ",")


def author_sort_text(authors):
    """Returns the text by which an author element is put in order: lower case, a leading "the " left out, only letters, digits, commas and spaces kept. Pure function."""
    text = authors.lower()
    if text.startswith("the "):
        text = text[4:]
    return re.sub(r"[^a-z0-9, ]", "", text).strip(" ,")


def title_sort_text(rest):
    """Returns the text by which the part after the date is put in order: lower case, asterisks removed, a leading article left out, only letters and digits kept. Pure function."""
    text = rest.replace("*", "").lower().lstrip()
    for article in ("a ", "an ", "the "):
        if text.startswith(article):
            text = text[len(article):]
            break
    return re.sub(r"[^a-z0-9]", "", text)


def date_sort_key(date, month, day):
    """Returns the tuple by which entries of one author are put in order. Pure function."""
    if date.startswith("n.d."):
        year, letter = 0, date[5:]
    elif date == "in press":
        year, letter = 99999, ""
    else:
        year, letter = int(date[:4]), date[4:]
    return year, letter, 1 if month else 0, MONTHS.get(month or "", 0), int(day) if day else 0


def without_fragment(address):
    return address.split("#", 1)[0].rstrip("/")


def findings_of_identifiers(address):
    """Returns a list of texts, one for each fault in the form of a DOI address. Pure function."""
    faults = []
    lowered = address.lower()
    if "doi.org/" not in lowered and not lowered.startswith("doi:"):
        return faults
    if not address.startswith("https://doi.org/"):
        return [f"a DOI is not written as https://doi.org/...: {address}"]
    doi = address[len("https://doi.org/"):]
    if not DOI_PATTERN.match(doi):
        faults.append(f"the DOI does not have the form 10.NNNN/...: {doi}")
    arxiv = ARXIV_DOI_PATTERN.match(doi)
    if arxiv:
        number = re.fullmatch(r"(\d{2})(\d{2})\.(\d+)(v\d+)?", arxiv.group(1))
        if not number or not 1 <= int(number.group(2)) <= 12:
            faults.append(f"the arXiv number does not have the form YYMM.NNNNN: {arxiv.group(1)}")
        else:
            wanted = 5 if int(number.group(1) + number.group(2)) >= 1501 else 4
            if len(number.group(3)) != wanted:
                faults.append(f"the arXiv number should have {wanted} digits after the point: {arxiv.group(1)}")
    return faults


def check(text, heading_text):
    """Returns (findings, counts, addresses) for the text of a file, or None when the heading is not found. findings is a list of (criterion, line_number, detail). Pure function."""
    raw_lines = text.split("\n")
    lines = without_code(raw_lines)
    section = list_section(lines, heading_text)
    if section is None:
        return None
    first, end = section
    findings = []
    entries = []
    for index in range(first, end):
        line = lines[index].strip()
        if not line or line.startswith("<!--"):
            continue
        number = index + 1
        match = ENTRY_PATTERN.match(line[2:].strip()) if line.startswith("- ") else None
        if match is None:
            findings.append(("entry_form", number, line[:120]))
            continue
        entry_text = line[2:].strip()
        addresses = ADDRESS_PATTERN.findall(entry_text)
        address = None
        if addresses:
            final = re.search(r"(https?://\S+)$", entry_text)
            if final is None or final.group(1) != addresses[-1] or final.group(1).endswith("."):
                findings.append(("entry_final_address", number, "the entry does not end with its address, or a period follows the address"))
            address = addresses[-1].rstrip(".")
            for one_address in addresses:
                for fault in findings_of_identifiers(one_address.rstrip(".")):
                    findings.append(("identifier_form", number, fault))
        if re.search(r"\bdoi:\s*10\.", entry_text, re.IGNORECASE):
            findings.append(("identifier_form", number, "a DOI is written with doi: and not as https://doi.org/..."))
        if "Retrieved" in entry_text and not RETRIEVAL_PATTERN.search(entry_text):
            findings.append(("retrieval_date_form", number, "expected: Retrieved Month D, YYYY, from <address>"))
        entries.append({"line": number, "authors": match.group("authors"), "date": match.group("date"), "month": match.group("month"), "day": match.group("day"), "rest": match.group("rest"), "address": address, "cited": 0})
    for earlier, later in zip(entries, entries[1:]):
        date_earlier = date_sort_key(earlier["date"], earlier["month"], earlier["day"])
        date_later = date_sort_key(later["date"], later["month"], later["day"])
        author_and_year_earlier = (author_sort_text(earlier["authors"]), date_earlier[0])
        author_and_year_later = (author_sort_text(later["authors"]), date_later[0])
        if author_and_year_earlier != author_and_year_later:
            if author_and_year_earlier > author_and_year_later:
                findings.append(("order", later["line"], f"{later['authors'][:60]} ({later['date']}) should stand before the entry of line {earlier['line']}"))
        elif date_earlier[1] == date_later[1]:
            findings.append(("same_author_and_date", later["line"], f"{later['authors']} ({later['date']}) stands twice; add letters after the date"))
        elif date_earlier[1] > date_later[1]:
            findings.append(("order", later["line"], f"{later['authors'][:60]} ({later['date']}) should stand before the entry of line {earlier['line']}"))
        elif (date_earlier[2:], title_sort_text(earlier["rest"])) > (date_later[2:], title_sort_text(later["rest"])):
            findings.append(("order", later["line"], f"the letters after the date of {later['authors'][:60]} ({later['date']}) and of the entry of line {earlier['line']} do not follow the order of their dates and titles"))
    count_citations = 0
    for index, line in enumerate(lines):
        if first - 1 <= index < end:
            continue
        number = index + 1
        for match in LINK_CITATION_PATTERN.finditer(line):
            count_citations += 1
            matching = [entry for entry in entries if entry["date"] == match.group("date") and entry_matches_citation(entry["authors"], match.group("authors"))]
            shown = f"[{match.group('authors')}, {match.group('date')}]"
            if len(matching) != 1:
                findings.append(("citation_resolves", number, f"{shown} matches {len(matching)} entries"))
                continue
            matching[0]["cited"] += 1
            if matching[0]["address"] and without_fragment(match.group("address")) != without_fragment(matching[0]["address"]):
                findings.append(("citation_links_to_its_entry", number, f"{shown} links to {match.group('address')}, its entry ends with {matching[0]['address']}"))
        for match in PLAIN_CITATION_PATTERN.finditer(line):
            findings.append(("citation_without_link", number, match.group(0)[:120]))
    for entry in entries:
        if entry["cited"] == 0:
            findings.append(("entry_is_cited", entry["line"], f"{entry['authors'][:60]} ({entry['date']}) is cited nowhere"))
    addresses = {}
    for line in lines:
        for address in ADDRESS_PATTERN.findall(line):
            cleaned = without_fragment(address.rstrip(".,;:"))
            addresses[cleaned] = addresses.get(cleaned, 0) + 1
    counts = {"entries_read": len(entries), "link_citations_read": count_citations, "distinct_addresses": len(addresses)}
    return sorted(findings, key=lambda finding: (finding[1], finding[0])), counts, addresses


def main(argv=None):
    parser = argparse.ArgumentParser(description="Checks a Markdown file of APA references by fixed steps. Writes no file and sends no request.")
    parser.add_argument("file")
    parser.add_argument("--list-heading", default="Reference list")
    parser.add_argument("--print-addresses", action="store_true")
    arguments = parser.parse_args(argv)
    path = Path(arguments.file)
    if path.stat().st_size > MOST_BYTES_READ:
        print("stopped\tthe file is larger than this program reads")
        return 2
    result = check(path.read_text(encoding="utf-8"), arguments.list_heading)
    if result is None:
        print(f"stopped\tno heading with the text: {arguments.list_heading}")
        return 2
    findings, counts, addresses = result
    for criterion, number, detail in findings:
        print(f"finding\t{criterion}\tline {number}\t{detail}")
    if arguments.print_addresses:
        for address in sorted(addresses):
            print(f"address\t{address}\t{addresses[address]}")
    for name, value in counts.items():
        print(f"{name}\t{value}")
    for criterion in CRITERIA:
        print(f"findings_of\t{criterion}\t{sum(1 for finding in findings if finding[0] == criterion)}")
    print(f"findings_in_all\t{len(findings)}")
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
