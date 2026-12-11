"""Checks that every quoted piece of an evidence table stands on the line of a document that the table cites for it.

Use: a helper agent (or a person) reports findings as a tab-separated table with one row per piece of evidence: an id, a line number of the document, and a piece of text copied from that line. This program reads the document and the table and says, for every row, whether the piece stands on the cited line exactly, stands there after a stated normalisation, stands on another line, or stands nowhere. It changes no file.

Written by the AI (Claude Fable 5.2, main conversation) on 2026-12-11 for the checks of helper reports in the investment-models project. Reusable: any document, any table with the three columns.

Run:  python -I -B check_quotes_on_lines.py --document D --evidence E.tsv [--id-column id] [--line-column line] [--quote-column quote]
Exit code 0: every piece stands on its cited line (exactly or after normalisation). Exit code 1: at least one does not. Exit code 2: an input cannot be read.

Output: labels and data only (tab-separated). `rows` counts the rows of the evidence table; the four classes add up to it.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

MAX_INPUT_BYTES = 50_000_000  # an input larger than this is refused, so memory use stays bounded


def normalise(text):
    """Returns the text without asterisks and backticks, with every run of white space as one space, in lower case, without white space at the ends. Pure function."""
    without_marks = text.replace("*", "").replace("`", "")
    return re.sub(r"\s+", " ", without_marks).strip().casefold()


def locate_piece(piece, lines, cited_line_number):
    """Says where a piece stands. `lines` is the document as a list of lines; `cited_line_number` counts from 1.

    Returns (class, line_number_found), where class is one of:
      'exact'        the piece is a substring of the cited line as it stands;
      'normalised'   it is a substring of the cited line after `normalise` was applied to both;
      'other_line'   it is not on the cited line, but on another line (exactly or normalised); line_number_found is the first such line;
      'nowhere'      it is on no line;
      'bad_line'     the cited line number is not a line of the document.
    Pure function.
    """
    if not (1 <= cited_line_number <= len(lines)):
        return "bad_line", 0
    cited = lines[cited_line_number - 1]
    if piece and piece in cited:
        return "exact", cited_line_number
    wanted = normalise(piece)
    if wanted and wanted in normalise(cited):
        return "normalised", cited_line_number
    for number, line in enumerate(lines, start=1):
        if (piece and piece in line) or (wanted and wanted in normalise(line)):
            return "other_line", number
    return "nowhere", 0


def read_text_bounded(path):
    """Reads a text file of at most MAX_INPUT_BYTES bytes as UTF-8. Raises ValueError for a larger file."""
    size = Path(path).stat().st_size
    if size > MAX_INPUT_BYTES:
        raise ValueError(f"{path}: {size} bytes is more than the limit of {MAX_INPUT_BYTES} bytes")
    return Path(path).read_text(encoding="utf-8")


def check_table(document_text, evidence_rows, id_column, line_column, quote_column):
    """Returns (counts by class, list of failing rows as (id, cited line as text, class, line found, start of piece)). Pure function."""
    lines = document_text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    counts = {"exact": 0, "normalised": 0, "other_line": 0, "nowhere": 0, "bad_line": 0}
    failing = []
    for row in evidence_rows:
        cited_text = (row.get(line_column) or "").strip()
        piece = row.get(quote_column) or ""
        try:
            cited = int(cited_text)
        except ValueError:
            cited = 0
        found_class, found_line = locate_piece(piece, lines, cited)
        counts[found_class] += 1
        if found_class not in ("exact", "normalised"):
            failing.append((row.get(id_column) or "", cited_text, found_class, found_line, piece[:90]))
    return counts, failing


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check that quoted pieces stand on the lines a table cites for them.")
    parser.add_argument("--document", required=True)
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--id-column", default="id")
    parser.add_argument("--line-column", default="line")
    parser.add_argument("--quote-column", default="quote")
    args = parser.parse_args(argv)
    try:
        document_text = read_text_bounded(args.document)
        evidence_text = read_text_bounded(args.evidence)
    except (OSError, ValueError) as problem:
        print(f"cannot_read\t{problem}")
        return 2
    rows = list(csv.DictReader(evidence_text.split("\n"), delimiter="\t", quoting=csv.QUOTE_NONE))
    rows = [row for row in rows if any((value or "").strip() for value in row.values())]
    counts, failing = check_table(document_text, rows, args.id_column, args.line_column, args.quote_column)
    print(f"document_lines\t{len(document_text.split(chr(10))) - (1 if document_text.endswith(chr(10)) else 0)}")
    print(f"rows\t{len(rows)}")
    for name in ("exact", "normalised", "other_line", "nowhere", "bad_line"):
        print(f"{name}\t{counts[name]}")
    ids = sorted({(row.get(args.id_column) or "") for row in rows})
    print(f"different_ids_with_evidence\t{len(ids)}")
    for failed in failing:
        print("not_on_cited_line\t" + "\t".join(str(part) for part in failed))
    return 0 if not failing else 1


if __name__ == "__main__":
    sys.exit(main())
