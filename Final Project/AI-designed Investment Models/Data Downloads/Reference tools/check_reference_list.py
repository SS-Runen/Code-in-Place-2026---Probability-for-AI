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
import calendar
import re
import sys
import unicodedata
from pathlib import Path

MOST_BYTES_READ = 5_000_000
CRITERIA = ("entry_form", "entry_final_address", "retrieval_date_form", "identifier_form", "order", "same_author_and_date", "citation_resolves", "citation_links_to_its_entry", "entry_is_cited", "citation_without_link")
DATE = r"\d{4}[a-z]?|n\.d\.(?:-[a-z])?|in press"
ENTRY_PATTERN = re.compile(r"^(?P<authors>.+?)\s\((?P<date>" + DATE + r")(?:,\s*(?P<month>[A-Z][a-z]+)\.?(?:\s(?P<day>\d{1,2}))?)?\)\.\s(?P<rest>.+)$")
CITATION_PREFIX_PATTERN = re.compile(r"\[(?P<authors>[^\]\[]+?),\s*(?P<date>" + DATE + r")(?:,\s*(?P<locator>[^\]]+))?\]\(")
PLAIN_CITATION_CLAUSE_PATTERN = re.compile(r"^(?:(?:see|e\.g\.,|cf\.)\s+)?(?P<authors>[^\W\d_][^()\[\];]*?),\s*(?P<date>" + DATE + r")(?:,\s*[^()]+)?$", re.UNICODE)
HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
RETRIEVAL_EXACT_PATTERN = re.compile(r"\bRetrieved\s+(?P<month>January|February|March|April|May|June|July|August|September|October|November|December)\s+(?P<day>\d{1,2}),\s+(?P<year>\d{4}),\s+from\s+https?://\S+$")
DOI_PATTERN = re.compile(r"^10\.\d{4,9}/[-._;()/:<>A-Za-z0-9]+$")
ARXIV_DOI_PATTERN = re.compile(r"^10\.48550/arxiv\.(.+)$", re.IGNORECASE)
MONTHS = {name: number for number, name in enumerate(("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"), start=1)}
MONTHS.update({name[:3]: number for name, number in list(MONTHS.items())})
STRUCTURAL_NON_AUTHOR_PREFIXES = frozenset({
    "section", "sections", "table", "tables", "figure", "figures", "appendix", "appendices",
    "entry", "entries", "chapter", "chapters", "part", "parts", "phase", "phases",
    "stage", "stages", "batch", "batches", "step", "steps", "commit", "commits",
    "version", "round", "pass", "cutoff", "cutoffs", "window", "windows",
    "box", "panel", "chart", "note", "notes", "slide", "line", "page",
    *(m.lower() for m in MONTHS),
})


def _valid_calendar_day(year_str, month_name, day_str):
    """Returns True iff month is valid in MONTHS and day (when given) falls within calendar days of that month."""
    if not month_name:
        return True
    m_num = MONTHS.get(month_name)
    if m_num is None:
        return False
    if not day_str:
        return True
    day_int = int(day_str)
    yr_int = int(year_str[:4]) if year_str and year_str[:4].isdigit() else 2024
    max_day = calendar.monthrange(yr_int, m_num)[1]
    return 1 <= day_int <= max_day


def _strip_inline_code_in_lines(block_lines):
    """Strips matched multi-backtick (possibly multi-line) inline code spans across contiguous block_lines while preserving element count 1:1. Pure function."""
    sep = "\u0001"
    joined = sep.join(block_lines)
    n = len(joined)
    out = []
    i = 0
    while i < n:
        if joined[i] != "`":
            out.append(joined[i])
            i += 1
            continue
        j = i
        while j < n and joined[j] == "`":
            j += 1
        tick_len = j - i
        k = j
        matched_end = -1
        while k < n:
            if joined[k] == "`":
                m = k
                while m < n and joined[m] == "`":
                    m += 1
                if (m - k) == tick_len:
                    matched_end = m
                    break
                k = m
            else:
                k += 1
        if matched_end != -1:
            for ch in joined[i:matched_end]:
                if ch in ("\n", sep):
                    out.append(ch)
            i = matched_end
        else:
            out.append(joined[i:j])
            i = j
    return "".join(out).split(sep)


def without_code(lines):
    """Returns lines with backtick/tilde fenced blocks (3+ chars) emptied and matched multi-backtick/multi-line inline code spans removed, keeping line count identical. Pure function."""
    cleaned = [""] * len(lines)
    fence_char = ""
    fence_len = 0
    block_indices = []
    block_lines = []

    def _flush_block():
        if not block_indices:
            return
        stripped = _strip_inline_code_in_lines(block_lines)
        for idx, s_line in zip(block_indices, stripped):
            cleaned[idx] = s_line
        block_indices.clear()
        block_lines.clear()

    for idx, line in enumerate(lines):
        s = line.lstrip(" ")
        leading_spaces = len(line) - len(s)
        if not fence_char:
            if leading_spaces <= 3 and len(s) >= 3 and s[0] in ("`", "~"):
                ch = s[0]
                run = 0
                while run < len(s) and s[run] == ch:
                    run += 1
                info = s[run:]
                if run >= 3 and (ch == "~" or "`" not in info):
                    _flush_block()
                    fence_char = ch
                    fence_len = run
                    cleaned[idx] = ""
                    continue
            if line.strip() == "" or HEADING_PATTERN.match(line):
                _flush_block()
                cleaned[idx] = line if line.strip() == "" else _strip_inline_code_in_lines([line])[0]
            else:
                block_indices.append(idx)
                block_lines.append(line)
        else:
            cleaned[idx] = ""
            if leading_spaces <= 3 and len(s) >= fence_len and s[0] == fence_char:
                run = 0
                while run < len(s) and s[run] == fence_char:
                    run += 1
                if run >= fence_len and s[run:].strip() == "":
                    fence_char = ""
                    fence_len = 0
    _flush_block()
    return cleaned


def extract_addresses(text):
    """Extracts http(s) URLs from text, preserving balanced parentheses (e.g. Wikipedia/SICI DOIs) while stripping trailing punctuation or unmatched outer ')'. Pure function."""
    out = []
    for m in re.finditer(r"https?://[^\s<>\[\]]+", text):
        url = m.group(0).rstrip(".,;:")
        while url.endswith(")") and url.count(")") > url.count("("):
            url = url[:-1].rstrip(".,;:")
        if url:
            out.append(url)
    return out


def iter_link_citations(line):
    """Yields dicts(authors, date, locator, address, start, end) for '[Authors, Date](url)' supporting balanced parentheses in addresses. Pure function."""
    pos = 0
    n = len(line)
    while pos < n:
        m = CITATION_PREFIX_PATTERN.search(line, pos)
        if not m:
            break
        addr_start = m.end()
        depth = 1
        cur = addr_start
        bad = False
        while cur < n and depth > 0:
            ch = line[cur]
            if ch.isspace():
                bad = True
                break
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    break
            cur += 1
        if not bad and depth == 0 and cur > addr_start:
            yield {
                "authors": m.group("authors"),
                "date": m.group("date"),
                "locator": m.group("locator"),
                "address": line[addr_start:cur],
                "start": m.start(),
                "end": cur + 1,
            }
            pos = cur + 1
        else:
            pos = m.end()


def iter_plain_citations(line):
    """Yields unlinked '(Authors, Date)' citation spans (supporting Unicode authors & semicolon-separated multi-citations, excluding month/structural prefixes and markdown link spans). Pure function."""
    link_spans = [(c["start"], c["end"]) for c in iter_link_citations(line)]
    for m in re.finditer(r"\(([^()\[\]]+)\)", line):
        s_idx, e_idx = m.start(), m.end()
        if s_idx > 0 and line[s_idx - 1] == "]":
            continue
        if any(ls <= s_idx and e_idx <= le for ls, le in link_spans):
            continue
        inner = m.group(1)
        matched_any = False
        for clause in re.split(r";\s*", inner):
            cm = PLAIN_CITATION_CLAUSE_PATTERN.match(clause.strip())
            if not cm:
                continue
            auth = cm.group("authors").strip()
            first_word = re.split(r"[\s,.:;0-9]+", auth.lower())[0] if auth else ""
            if first_word in STRUCTURAL_NON_AUTHOR_PREFIXES:
                continue
            matched_any = True
        if matched_any:
            yield m.group(0)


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
    """Returns the number of authors in an author element such as 'Aa, B., & Cc, D.' (2), 'Center for X & Scale Y.' (2), 'AT & T, & Doe, J.' (2), 'Group Name.' (1), or ellipsis lists (written count). Pure function."""
    text = re.sub(r",?\s*(?:\.\s*\.\s*\.|…)\s*", "\u0000", authors)
    if re.search(r",\s*&\s+", text):
        parts = re.split(r"(?<=\.),\s*(?:&\s+)?|,\s*&\s+|\u0000", text)
    else:
        parts = re.split(r"(?<=\.),\s*(?:&\s+)?|,?\s+&\s+|\u0000", text)
    return len([part for part in parts if part.strip(" ,.")])


def entry_matches_citation(entry_authors, citation_authors):
    """Says whether the author text of a citation names the author element of an entry, by the rules in the description of the program. Pure function."""
    cited = citation_authors.strip()
    if entry_authors.rstrip(".") == cited.rstrip("."):
        return True
    count = count_of_authors(entry_authors)
    if cited.endswith(" et al."):
        lead = cited[: -len(" et al.")]
        return count >= 3 and (entry_authors.startswith(lead + ",") or entry_authors.startswith(lead + " "))
    if " & " in cited:
        first, second = cited.split(" & ", 1)
        if count != 2:
            return False
        first_ok = entry_authors.startswith(first + ",") or entry_authors.startswith(first + " &")
        second_ok = re.search(r"&\s+" + re.escape(second) + r"(?:,|\.|$)", entry_authors) is not None
        return first_ok and second_ok
    return count == 1 and (entry_authors.startswith(cited + ",") or entry_authors.rstrip(".") == cited.rstrip("."))


LATIN_SORT_TRANSLITERATION = str.maketrans({
    "ø": "o",
    "ł": "l",
    "ð": "d",
    "đ": "d",
    "þ": "th",
    "ß": "ss",
    "æ": "ae",
    "œ": "oe",
})


def author_sort_text(authors):
    """Returns Unicode-normalized text by which an author element is sorted: NFKD diacritics folded, non-decomposing Latin characters transliterated, lower case, leading 'the ' stripped, only ASCII letters, digits, commas, and spaces kept. Pure function."""
    nfkd = unicodedata.normalize("NFKD", authors)
    folded = "".join(ch for ch in nfkd if unicodedata.category(ch) != "Mn")
    text = folded.lower().translate(LATIN_SORT_TRANSLITERATION)
    if text.startswith("the "):
        text = text[4:]
    return re.sub(r"[^a-z0-9, ]", "", text).strip(" ,")


def title_sort_text(rest):
    """Returns Unicode-normalized text by which the part after the date is put in order: lower case, non-decomposing Latin characters transliterated, asterisks removed, leading article left out, only letters and digits kept. Pure function."""
    nfkd = unicodedata.normalize("NFKD", rest)
    folded = "".join(ch for ch in nfkd if unicodedata.category(ch) != "Mn")
    text = folded.replace("*", "").lower().translate(LATIN_SORT_TRANSLITERATION).lstrip()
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
        m_name = match.group("month")
        m_day = match.group("day")
        if m_name is not None and not _valid_calendar_day(match.group("date"), m_name, m_day):
            findings.append(("entry_form", number, f"invalid calendar month/day: {m_name} {m_day or ''}".strip()))
            continue
        entry_text = line[2:].strip()
        addresses = extract_addresses(entry_text)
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
        if re.search(r"\bRetrieved\b", entry_text):
            rm = RETRIEVAL_EXACT_PATTERN.search(entry_text)
            if not rm or not _valid_calendar_day(rm.group("year"), rm.group("month"), rm.group("day")):
                findings.append(("retrieval_date_form", number, "expected: Retrieved Month D, YYYY, from <address>"))
        entries.append({"line": number, "authors": match.group("authors"), "date": match.group("date"), "month": m_name, "day": m_day, "rest": match.group("rest"), "address": address, "cited": 0})
    seen_author_date = {}
    for entry in entries:
        ad_key = (author_sort_text(entry["authors"]), entry["date"])
        if ad_key in seen_author_date:
            findings.append(("same_author_and_date", entry["line"], f"{entry['authors']} ({entry['date']}) stands twice (first on line {seen_author_date[ad_key]['line']}); add letters after the date"))
        else:
            seen_author_date[ad_key] = entry
    for earlier, later in zip(entries, entries[1:]):
        date_earlier = date_sort_key(earlier["date"], earlier["month"], earlier["day"])
        date_later = date_sort_key(later["date"], later["month"], later["day"])
        author_and_year_earlier = (author_sort_text(earlier["authors"]), date_earlier[0])
        author_and_year_later = (author_sort_text(later["authors"]), date_later[0])
        if author_and_year_earlier != author_and_year_later:
            if author_and_year_earlier > author_and_year_later:
                findings.append(("order", later["line"], f"{later['authors'][:60]} ({later['date']}) should stand before the entry of line {earlier['line']}"))
        elif date_earlier[1] > date_later[1]:
            findings.append(("order", later["line"], f"{later['authors'][:60]} ({later['date']}) should stand before the entry of line {earlier['line']}"))
        elif (date_earlier[2:], title_sort_text(earlier["rest"])) > (date_later[2:], title_sort_text(later["rest"])):
            findings.append(("order", later["line"], f"the letters after the date of {later['authors'][:60]} ({later['date']}) and of the entry of line {earlier['line']} do not follow the order of their dates and titles"))
    count_citations = 0
    for index, line in enumerate(lines):
        if first - 1 <= index < end:
            continue
        number = index + 1
        for match in iter_link_citations(line):
            count_citations += 1
            matching = [entry for entry in entries if entry["date"] == match["date"] and entry_matches_citation(entry["authors"], match["authors"])]
            shown = f"[{match['authors']}, {match['date']}]"
            if len(matching) != 1:
                findings.append(("citation_resolves", number, f"{shown} matches {len(matching)} entries"))
                continue
            matching[0]["cited"] += 1
            entry_addr = matching[0]["address"]
            if entry_addr is None or without_fragment(match["address"]) != without_fragment(entry_addr):
                findings.append(("citation_links_to_its_entry", number, f"{shown} links to {match['address']}, its entry ends with {entry_addr or '<no address>'}"))
        for plain_txt in iter_plain_citations(line):
            findings.append(("citation_without_link", number, plain_txt[:120]))
    for entry in entries:
        if entry["cited"] == 0:
            findings.append(("entry_is_cited", entry["line"], f"{entry['authors'][:60]} ({entry['date']}) is cited nowhere"))
    addresses = {}
    for line in lines:
        for address in extract_addresses(line):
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
