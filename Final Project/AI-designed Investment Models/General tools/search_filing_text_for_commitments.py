#!/usr/bin/env python3
"""Search the whole text of a report for off-balance-sheet commitments, wherever in the submission they stand.

Written by the AI (Claude Fable 5.2) on 2026-11-25, on the student's orders of 21:31 and 21:32 (decision record,
entries 205 and 206). The design is in "Work in progress.md", section 3.2. The student's requirement: the disclosures
"must be found despite weak or hard-to-find and distant pointers to them", also far from the balance sheet.

How a submission is read. Every text document of the complete submission (the main report and every exhibit; not
pictures, archives or tagged-data files) is cut into passages: a table row is one passage, other text is cut at
paragraph and line ends. Each passage keeps its document, its number in the submission, and its distance in passages
from the balance sheet (the first table row that holds "total liabilities and ... equity" or "total assets" with a
number; an empty distance means no such row was found, "other document" that the passage is in another document).

Four ways in which a passage is caught; the way is written beside each passage:
  words and amount       the passage holds words of a family (FAMILIES below) and a money amount
  words, amount follows  the passage holds the words and no amount, and it is a heading or a lead-in (it ends with a
                         colon or holds "as follows", "following", "below" or "table"): the run of passages with
                         amounts that begins within LEAD_IN_GAP passages after it is caught, up to LOOK_AHEAD passages
                         not past the next heading, and not from table rows on into sentences or the reverse
  under a heading        the passage holds an amount and stands in a section whose heading holds words of a family,
                         even if the passage itself holds none of them (a table of years and amounts)
  by pointer             a passage with words of a family points to another place of the same document ("see Note 12",
                         "Note 12 to the financial statements"); the passages with amounts in that note are caught even
                         if they hold none of the words
Nothing depends on being near the balance sheet.

Both sides are searched, on the student's ruling of entry 211: what the company has bound itself to pay or may lose,
and what others have bound themselves to pay it or it may gain (contracted revenue not yet recognized, backlog,
lease payments to be received, milestone payments, possible gains). "take-or-pay" stands in a family of each side,
because the words alone do not say which side the company is on.

What counts as a money amount: a number with a currency sign; a number followed by "million", "billion" or
"thousand"; in a table row, a number of at least three digits or with a thousands comma that is not a year.

What this tool does not do: it does not understand meaning (wording outside FAMILIES is missed unless a heading or a
pointer leads to it); it does not read pictures or scanned pages; it shows passages and their amounts, it does not
decide which amount is a total, and one commitment can be caught in several passages.

Commands
  search   Search complete submissions that are on disk; write one table of caught passages per call and print counts.
  recall   For one submission on disk and a list of amounts that the company tagged itself, say for each amount
           whether a caught passage holds it (at the scales of ones, thousands, millions or billions).

Run:  python -I -B search_filing_text_for_commitments.py search --out TABLE FILE [FILE ...]
      python -I -B search_filing_text_for_commitments.py recall --amounts 103770000000,33508000000 FILE
Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import html
import re
import sys
from pathlib import Path
from typing import Iterator

MAX_FILE_BYTES = 80_000_000
LOOK_AHEAD = 12
MAX_SECTION_PASSAGES = 80
MAX_POINTER_PASSAGES = 150
MAX_TEXT = 500
SKIPPED_TYPES = ("GRAPHIC", "ZIP", "EXCEL", "PDF", "XML", "JSON")
FAMILIES: tuple[tuple[str, re.Pattern], ...] = tuple((name, re.compile(pattern, re.I)) for name, pattern in (
    ("purchase and spending commitments", r"purchase\s+(?:obligation|commitment)|(?:unconditional|firm|non-?cancell?able)\s+(?:purchase|commitment|obligation|order|contract|agreement)|take[- ]or[- ]pay|minimum\s+(?:purchase|volume|quantity|spend|payment|annual|commitment)|committed\s+to\s+(?:purchase|spend|invest|fund|acquire|pay|buy|build|construct)|obligat(?:ed|ion)\s+to\s+(?:purchase|spend|pay|fund|acquire|buy|invest)|(?:capital|construction|supply|capacity|spending|contractual)\s+commitment|commitments?\s+(?:to\s+(?:purchase|spend|invest|fund|acquire|build|construct)|for\s+(?:capital|construction|the\s+purchase|the\s+construction))|contractual\s+obligations?|open\s+purchase\s+orders|purchase\s+orders\s+outstanding"),
    ("lease commitments", r"not\s+yet\s+commenced|have\s+not\s+commenced|(?:future|minimum)\s+(?:minimum\s+)?(?:lease|rental)\s+(?:payment|commitment|obligation)|lease\s+(?:commitment|obligation)s?|operating\s+leases?\s+(?:commitment|obligation)|build[- ]to[- ]suit|non-?cancell?able\s+(?:operating\s+)?leases?"),
    ("guarantees and indemnities", r"guarant(?:ee|y|eed|ees|ies|or)\b|indemnif|maximum\s+(?:potential|exposure)|standby\s+letters?\s+of\s+credit|letters?\s+of\s+credit|surety\s+bond|performance\s+bond|keep-?well|support\s+agreement"),
    ("lending and investment commitments", r"unfunded\s+(?:commitment|loan|capital)|(?:loan|lending|credit)\s+commitments?|commitments?\s+to\s+(?:extend|lend|originate)|unused\s+(?:lines?|commitment|credit)|undrawn\s+commitment|capital\s+calls?|commitments?\s+to\s+(?:invest|fund|contribute)"),
    ("penalties and contingencies", r"termination\s+(?:fee|penalt|payment)|early\s+termination|liquidated\s+damages|penalt(?:y|ies)\b|loss\s+contingenc|contingent\s+(?:liabilit|obligation|payment|consideration)|earn-?out|reasonably\s+possible\s+loss|shortfall\s+(?:fee|payment|penalt)|make-?whole"),
    ("revenue and receipts under contract, not yet recognized", r"remaining\s+performance\s+obligations?|\bbacklog\b|contracted\s+(?:but\s+)?not\s+(?:yet\s+)?(?:recognized|billed|delivered)|not\s+yet\s+(?:been\s+)?recognized\s+as\s+revenue|unbilled\s+(?:contract|backlog)|minimum\s+(?:spend|purchase|volume|revenue)\s+commitments?\s+(?:from|by|of)\s+(?:our\s+)?customers?|customers?\s+(?:have\s+)?(?:committed|agreed)\s+to\s+(?:purchase|spend|pay)|firm\s+orders|(?:future\s+)?(?:minimum\s+)?(?:lease|rental)\s+(?:payments|income|receipts)\s+(?:to\s+be\s+)?receiv|payments\s+to\s+be\s+received|eligible\s+to\s+receive\s+(?:up\s+to|milestone)|milestone\s+payments?\s+(?:of|up\s+to|totaling)|gain\s+contingenc|contingent\s+(?:gain|asset|consideration\s+receivable)|take[- ]or[- ]pay"),
    ("off-balance-sheet named as such", r"off[- ]balance[- ]sheet|not\s+(?:recorded|recognized|reflected|included)\s+(?:on|in)\s+(?:the|our)\s+(?:consolidated\s+)?balance\s+sheets?|unrecorded|unconsolidated\s+(?:entit|variable|affiliate)|variable\s+interest\s+entit|commitments?\s+and\s+contingenc"),
))
MONEY = re.compile(r"(?:(?:US\s?|U\.S\.\s?|C|A|HK|NT|R)?[$€£¥]|\b(?:USD|EUR|GBP|RMB|CNY|JPY|CAD|AUD|CHF|Rs\.?)\s?)\s?\(?\d[\d,]*(?:\.\d+)?\)?(?:\s*(?:thousand|million|billion|trillion))?|\b\d[\d,]*(?:\.\d+)?\s*(?:thousand|million|billion|trillion)\b", re.I)
TABLE_NUMBER = re.compile(r"(?<![\w.])\(?\d{1,3}(?:,\d{3})+(?:\.\d+)?\)?(?![\w%])|(?<![\w.,])\(?\d{3,}(?:\.\d+)?\)?(?![\w%,])")
YEAR = re.compile(r"^\(?(?:19|20)\d\d\)?$")
BALANCE_SHEET = re.compile(r"total\s+liabilities\s+and\s+(?:\w+\W+){0,4}?(?:equity|deficit|capital)|^total\s+assets\b", re.I)
HEADING_NOTE = re.compile(r"^(?:note|item)\s+(\d{1,2}[A-Za-z]?)\b[\s.:—–-]*(.{0,150})$|^(\d{1,2})\.\s+([A-Z][^.]{3,150})$", re.I)
POINTER = re.compile(r"\b(?:see|refer\s+to|described\s+in|discussed\s+in|included\s+in|disclosed\s+in|set\s+forth\s+in|in)\s+(?:the\s+)?(?:accompanying\s+)?note\s+(\d{1,2}[A-Za-z]?)\b|\bnote\s+(\d{1,2}[A-Za-z]?)\s+(?:to|of)\s+(?:the|our)\s+(?:consolidated\s+)?financial\s+statements", re.I)
LEAD_IN = re.compile(r":\s*$|\b(?:as\s+follows|following|below|table)\b", re.I)
LEAD_IN_GAP = 3
RESULT_COLUMNS = ["file", "document", "passage", "is_table_row", "distance_from_balance_sheet", "family", "caught_by", "amounts", "text"]


def clean(piece: str) -> str:
    piece = re.sub(r"(?s)<[^>]{0,2000}>", " ", piece)
    return re.sub(r"\s+", " ", html.unescape(piece).replace("\xa0", " ").replace("​", " ")).strip()


def passages_of_document(document: str) -> Iterator[tuple[bool, str]]:
    """Cut one text document into passages: (is a table row, text)."""
    document = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", document)
    is_html = bool(re.search(r"(?i)<(?:p|div|tr|td|font|span)\b", document))  # in a plain-text document every line is a passage
    for piece in re.split(r"(?is)(<tr\b.*?</tr>)", document):
        if piece[:3].lower() == "<tr":
            line = clean(piece)
            if line:
                yield True, line
        else:
            # block ends become a marker; tags are removed from the whole piece first, because a tag can run over a line end
            piece = re.sub(r"(?i)<br\s*/?>|</?p\b[^>]*>|</?div\b[^>]*>|</table>|</?h\d\b[^>]*>|</?li\b[^>]*>", "\x00", piece)
            piece = re.sub(r"(?s)<[^>]{0,2000}>", " ", piece)
            for line in re.split(r"\x00|\n\s*\n" if is_html else r"\x00|\n", piece):
                line = clean(line)
                if line:
                    yield False, line


def passages_of_submission(text: str) -> list[tuple[str, bool, str]]:
    """Return [(document label, is a table row, text)] for every text document of a complete submission, in order."""
    found: list[tuple[str, bool, str]] = []
    parts = text.split("<DOCUMENT>")
    if len(parts) == 1:
        parts = ["", text]
    for number, part in enumerate(parts[1:], start=1):
        match = re.search(r"<TYPE>([^\n<]+)", part[:600])
        kind = match.group(1).strip() if match else "text"
        if kind in SKIPPED_TYPES or kind.startswith("EX-101") or "\nbegin 644" in part[:3000]:
            continue
        label = f"{number} {kind}"
        for is_row, line in passages_of_document(part):
            found.append((label, is_row, line))
    return found


def amounts_in(text: str, is_row: bool) -> list[str]:
    """The money amounts of a passage, as written. In a table row plain numbers count too, except years. Pure."""
    found = [match.group(0).strip() for match in MONEY.finditer(text)]
    if is_row:
        for match in TABLE_NUMBER.finditer(text):
            number = match.group(0)
            if not YEAR.match(number) and not any(number in already for already in found):
                found.append(number)
    return found


def families_in(text: str) -> list[str]:
    return [name for name, pattern in FAMILIES if pattern.search(text)]


def is_heading(is_row: bool, text: str) -> bool:
    """A short passage without a sentence end or a colon at its end that is not a table row with numbers: taken as a heading."""
    return len(text) <= 160 and not text.rstrip().endswith((".", ";", ",", ":")) and not (is_row and TABLE_NUMBER.search(text)) and bool(re.search(r"[A-Za-z]{3}", text))


def search_submission(text: str) -> list[dict]:
    """Return the caught passages of one complete submission, each a dict with the columns of RESULT_COLUMNS except "file".
    A passage that is caught in several ways or for several families is returned once per family, with the ways joined. Pure."""
    passages = passages_of_submission(text)
    balance: dict[str, int] = {}
    first_balance = None
    for index, (label, is_row, line) in enumerate(passages):
        if is_row and label not in balance and BALANCE_SHEET.search(line) and TABLE_NUMBER.search(line):
            balance[label] = index
            if first_balance is None:
                first_balance = index
    amounts = [amounts_in(line, is_row) for (_label, is_row, line) in passages]
    caught: dict[tuple[int, str], set[str]] = {}

    def catch(index: int, family: str, way: str) -> None:
        caught.setdefault((index, family), set()).add(way)

    # notes of each document: where each numbered note begins
    note_start: dict[tuple[str, str], int] = {}
    heading_at: list[int] = []
    for index, (label, is_row, line) in enumerate(passages):
        if is_heading(is_row, line):
            heading_at.append(index)
            match = HEADING_NOTE.match(line)
            if match:
                number = (match.group(1) or match.group(3) or "").upper()
                if (match.group(1) and line.lower().startswith("note")) or match.group(3):
                    note_start.setdefault((label, number), index)
    note_starts_sorted = sorted(set(note_start.values()))
    heading_position = {index: position for position, index in enumerate(heading_at)}

    def end_of_note(start: int) -> int:
        later = [position for position in note_starts_sorted if position > start]
        limit = later[0] if later else len(passages)
        return min(limit, start + MAX_POINTER_PASSAGES)

    for index, (label, is_row, line) in enumerate(passages):
        families = families_in(line)
        if not families:
            continue
        for family in families:
            if amounts[index]:
                catch(index, family, "words and amount")
            elif is_heading(is_row, line) or LEAD_IN.search(line):
                seen = run_is_rows = False
                for ahead in range(index + 1, min(index + 1 + LOOK_AHEAD, len(passages))):
                    if passages[ahead][0] != label or is_heading(passages[ahead][1], passages[ahead][2]):
                        break
                    if amounts[ahead]:
                        if seen and passages[ahead][1] != run_is_rows:
                            break  # the run of table rows (or of sentences) has ended
                        seen, run_is_rows = True, passages[ahead][1]
                        catch(index, family, "words, amount follows")
                        catch(ahead, family, "words, amount follows")
                    elif seen or ahead > index + LEAD_IN_GAP:
                        break
            if is_heading(is_row, line):
                position = heading_position.get(index, -1)
                # the section runs to the next heading outside a table that is a new numbered note or item or holds no words of a family, or to the cap
                end = len(passages)
                for later in heading_at[position + 1:] if position >= 0 else []:
                    if later > index + 1 and not passages[later][1] and (HEADING_NOTE.match(passages[later][2]) or not families_in(passages[later][2])):
                        end = later
                        break
                end = min(end, index + 1 + MAX_SECTION_PASSAGES)
                for inside in range(index + 1, end):
                    if passages[inside][0] != label:
                        break
                    if amounts[inside]:
                        catch(inside, family, "under a heading")
            for match in POINTER.finditer(line):
                number = (match.group(1) or match.group(2)).upper()
                start = note_start.get((label, number))
                if start is None:
                    starts = [position for (other_label, other_number), position in note_start.items() if other_number == number]
                    start = min(starts) if starts else None
                if start is None or start == index:
                    continue
                for inside in range(start, end_of_note(start)):
                    if amounts[inside]:
                        catch(inside, family, f"by pointer to note {number}")
    rows: list[dict] = []
    for (index, family) in sorted(caught):
        label, is_row, line = passages[index]
        if label in balance:
            distance: object = index - balance[label]
        elif first_balance is not None:
            distance = "other document"
        else:
            distance = ""
        rows.append({"document": label, "passage": index, "is_table_row": "yes" if is_row else "no", "distance_from_balance_sheet": distance, "family": family,
                     "caught_by": "; ".join(sorted(caught[(index, family)])), "amounts": " | ".join(amounts[index][:12]), "text": line[:MAX_TEXT]})
    return rows


def number_of(amount: str) -> float | None:
    """The number in an amount as written, with 'million' and the like applied; None if it holds no number. Pure."""
    match = re.search(r"\d[\d,]*(?:\.\d+)?", amount)
    if not match:
        return None
    value = float(match.group(0).replace(",", ""))
    lowered = amount.lower()
    for word, factor in (("trillion", 1e12), ("billion", 1e9), ("million", 1e6), ("thousand", 1e3)):
        if word in lowered:
            return value * factor
    return value


def amount_is_held(tagged: float, written: list[str]) -> bool:
    """Whether a tagged amount stands among amounts as written, at the scale of ones, thousands, millions or billions,
    allowing for the rounding of the written number (half a unit of its last digit). Pure."""
    for amount in written:
        value = number_of(amount)
        if value is None or value == 0:
            continue
        digits = re.search(r"\d[\d,]*(?:\.(\d+))?", amount)
        decimals = len(digits.group(1)) if digits and digits.group(1) else 0
        words = any(word in amount.lower() for word in ("thousand", "million", "billion", "trillion"))
        for scale in ((1.0,) if words else (1.0, 1e3, 1e6, 1e9)):
            unit = scale * (number_of("1 " + next((word for word in ("trillion", "billion", "million", "thousand") if word in amount.lower()), "")) or 1.0)
            if abs(abs(tagged) - value * scale) <= 0.5 * unit * 10 ** (-decimals) + 1e-9:
                return True
    return False


def read_text(path: Path) -> str:
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ValueError(f"{path.name} is larger than the limit")
    with open(path, encoding="latin-1") as source:
        return source.read(MAX_FILE_BYTES)


def command_search(arguments: argparse.Namespace) -> int:
    target = Path(arguments.out)
    if target.exists():
        print(f"refused | {target} exists; this command replaces nothing")
        return 2
    with open(target, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=RESULT_COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for name in sorted(arguments.files):
            path = Path(name)
            rows = search_submission(read_text(path))
            for row in rows:
                writer.writerow({"file": path.name, **row})
            by_family: dict[str, int] = {}
            far = 0
            for row in rows:
                by_family[row["family"]] = by_family.get(row["family"], 0) + 1
                far += row["distance_from_balance_sheet"] == "other document" or (isinstance(row["distance_from_balance_sheet"], int) and abs(row["distance_from_balance_sheet"]) > 500)
            print(f"file | {path.name[:70]} | caught passages {len(rows)} | more than 500 passages from the balance sheet or in another document {far} | " + " | ".join(f"{family} {count}" for family, count in sorted(by_family.items())))
    return 0


def command_recall(arguments: argparse.Namespace) -> int:
    rows = search_submission(read_text(Path(arguments.file)))
    everything = passages_of_submission(read_text(Path(arguments.file)))
    for text in arguments.amounts.split(","):
        tagged = float(text)
        holders = [row for row in rows if amount_is_held(tagged, row["amounts"].split(" | "))]
        anywhere = sum(1 for (_label, is_row, line) in everything if amount_is_held(tagged, amounts_in(line, is_row)))
        first = holders[0] if holders else None
        print(f"amount | {text} | caught passages that hold it {len(holders)} | passages of the submission that hold it {anywhere} | " + (f"first: [{first['family']}; {first['caught_by']}; distance {first['distance_from_balance_sheet']}] {first['text'][:160]}" if first else "NOT CAUGHT"))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("search")
    search.add_argument("--out", required=True, help="table of caught passages; must not exist")
    search.add_argument("files", nargs="+")
    recall = commands.add_parser("recall")
    recall.add_argument("--amounts", required=True, help="tagged amounts, separated by commas")
    recall.add_argument("file")
    arguments = parser.parse_args()
    return {"search": command_search, "recall": command_recall}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
