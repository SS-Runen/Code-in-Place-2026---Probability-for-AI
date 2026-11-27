"""Look for a table of quarterly high and low share prices in the text of annual reports, by one fixed rule.

One-off script of the AI (decision record, entry 118). The rule was written before any result was seen:
  1. Tags are removed from the filing's text and runs of white space become one space.
  2. A "row" is a quarter label ("First Quarter", "1st Quarter", "Quarter ended March 31, 2007", "March 31, 2007" ...)
     followed within 40 characters by two amounts with two decimals (a "$" may stand before each).
  3. A "table" is four or more rows within 2,500 characters, where the 600 characters before the first row hold both
     the words "high" and "low" (in any case).
  4. The first table in the filing is reported.
The script reads each file up to 60 MB, changes nothing, and prints labels and data only.

Run:  python -I -B extract_price_tables.py --folder "<project>/Data downloads/SEC filings" --pattern "sample 10-K CIK *.txt"
"""
import argparse
import html
import re
from pathlib import Path

MAX_BYTES = 60_000_000
QUARTER = r"(?:(?:First|Second|Third|Fourth|1st|2nd|3rd|4th)\s+Quarter|Quarter\s+ended\s+[A-Z][a-z]+\s+\d{1,2},?\s+\d{4}|(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4})"
AMOUNT = r"\$?\s?(\d{1,4}\.\d{2})"
ROW = re.compile(QUARTER + r"[^0-9$]{0,40}" + AMOUNT + r"[^0-9$]{0,12}" + AMOUNT, re.IGNORECASE)


def plain_text(raw: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


def first_table(text: str) -> tuple[int, list[tuple[float, float]]] | None:
    """Return (position, rows) of the first table by the rule, or None."""
    matches = list(ROW.finditer(text))
    for index, match in enumerate(matches):
        group = [other for other in matches[index:index + 16] if other.start() - match.start() <= 2500]
        before = text[max(0, match.start() - 600):match.start()].lower()
        if len(group) >= 4 and "high" in before and "low" in before:
            return match.start(), [(float(row.group(1)), float(row.group(2))) for row in group]
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--folder", required=True)
    parser.add_argument("--pattern", required=True)
    parser.add_argument("--show", type=int, default=260, help="characters of text shown from 200 before the first row")
    arguments = parser.parse_args()
    found = files = 0
    for path in sorted(Path(arguments.folder).glob(arguments.pattern))[:200]:
        files += 1
        with open(path, "rb") as handle:
            raw = handle.read(MAX_BYTES).decode("latin-1")
        name = (re.search(r"COMPANY CONFORMED NAME:\s*([^\n]+)", raw) or ["", "?"])[1].strip()
        company = (re.search(r"CENTRAL INDEX KEY:\s*(\d+)", raw) or ["", "?"])[1].lstrip("0")
        text = plain_text(raw)
        table = first_table(text)
        if table is None:
            rows_anywhere = len(ROW.findall(text))
            print(f"file | {company} | {name} | table found: no | quarter rows anywhere in the text: {rows_anywhere} | mentions 'no established public trading market': {'yes' if re.search(r'no (established )?public (trading )?market', text, re.IGNORECASE) else 'no'}")
            continue
        found += 1
        position, rows = table
        print(f"file | {company} | {name} | table found: yes | rows {len(rows)} | first row {rows[0]} | rows where the two amounts differ {sum(1 for first, second in rows if first != second)} | text: {text[max(0, position - 200):position + arguments.show - 200]!r}")
    print(f"files | {files} | with a table by the rule | {found}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
