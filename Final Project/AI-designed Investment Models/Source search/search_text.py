#!/usr/bin/env python3
"""Keyword search with BM25 ranking over passages of local text files.

Written by the AI (Claude Fable 5.2) on 2026-11-25 for the variant "AI-designed Investment Models".

The student encouraged deterministic search where it is more efficient than search by an AI model
(decision record, entry 8). This tool is that search: the same files and the same query always give
the same ranked list, and every query is written into a log.

How it works, in short (the document "How the search works.md" says more):
  - A text file is cut into passages (paragraphs, or the rows of a table) and each passage is stored
    with a pointer: the file and the lines, the page or the row it came from.
  - The passages go into a full-text index of SQLite (its FTS5 module), which lies in one file on disk.
  - A query is a few words. SQLite ranks the passages by BM25: a passage ranks higher the more often
    it holds the query's words, more so for rare words, less so for long passages.
  - Names written as one word, such as PaymentsForRepurchaseOfCommonStock, are also stored split
    into their words, so that the query "repurchase common stock" finds them.

Commands (run with: python -I -B search_text.py ...):

    add --corpus NAME --file PATH [--kind paragraphs|pages|rows] [--delimiter TAB|COMMA] [--replace]
    query --corpus NAME|all [--mode any|all|phrase] [--top N] [--no-log] WORDS...
    list

Reads: the files it is given. Writes: the index file and, for each query, one entry in the query log.
A file that was indexed before with other content is indexed anew only with --replace (input of the
person who runs the tool). Output: labels and data only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import re
import sqlite3
import sys
from pathlib import Path
from typing import Iterable, Iterator

HERE = Path(__file__).resolve().parent
DEFAULT_INDEX = HERE / "index" / "search.sqlite"
DEFAULT_LOG = HERE / "Query log.md"

MAX_FILE_BYTES = 300 * 1024**2
MAX_PASSAGES_PER_FILE = 3_000_000
MAX_PASSAGE_CHARACTERS = 1_500
MAX_LINE_CHARACTERS = 1_000_000
INSERT_BATCH = 2_000
CHUNK_BYTES = 1024**2
SNIPPET_CHARACTERS = 240


def split_camel_case(word: str) -> list[str]:
    """Split a name written as one word into its words: 'NetCashProvidedByUsedIn' -> ['Net', 'Cash', 'Provided', 'By', 'Used', 'In']."""
    return re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|[0-9]+", word)


def prepare_text(text: str) -> str:
    """Return the text as it is indexed: the original, followed by the split form of every word that is written in mixed case."""
    extra: list[str] = []
    for word in re.findall(r"[A-Za-z][A-Za-z0-9]*", text):
        parts = split_camel_case(word)
        if len(parts) > 1:
            extra.extend(parts)
    return text if not extra else text + " " + " ".join(extra)


def query_tokens(words: Iterable[str]) -> list[str]:
    """Turn the words of a query into plain tokens: letters and digits only, mixed-case names split."""
    tokens: list[str] = []
    for word in words:
        for piece in re.findall(r"[A-Za-z0-9]+", word):
            parts = split_camel_case(piece)
            tokens.extend(parts if len(parts) > 1 else [piece])
    return tokens


def match_expression(tokens: list[str], mode: str) -> str:
    """Build the expression that SQLite's full-text search takes. Every token is quoted, so no token can act as a command."""
    quoted = ['"' + token.replace('"', "") + '"' for token in tokens]
    if mode == "phrase":
        return '"' + " ".join(token.replace('"', "") for token in tokens) + '"'
    return (" AND " if mode == "all" else " OR ").join(quoted)


def passages_by_paragraph(lines: Iterable[str], with_pages: bool = False) -> Iterator[tuple[str, str]]:
    """Yield (pointer, text) for each paragraph of a text; a form feed ends a paragraph and starts a new page.

    The pointer names the lines, counted from 1, and with with_pages=True also the page, counted from 1.
    A paragraph longer than MAX_PASSAGE_CHARACTERS is cut at line ends.
    """
    page = 1
    buffer: list[str] = []
    first_line = 0
    size = 0

    def flush(last_line: int) -> Iterator[tuple[str, str]]:
        nonlocal buffer, size
        if buffer:
            where = f"lines {first_line}-{last_line}"
            yield (f"page {page}, {where}" if with_pages else where), " ".join(buffer)
        buffer, size = [], 0

    line_number = 0
    for line_number, raw in enumerate(lines, start=1):
        pieces = raw.split("\f")
        for index, piece in enumerate(pieces):
            if index > 0:
                yield from flush(line_number - 1 if not buffer else line_number)
                page += 1
            text = piece.strip()
            if not text:
                yield from flush(line_number - 1)
                continue
            if not buffer:
                first_line = line_number
            buffer.append(text[:MAX_LINE_CHARACTERS])
            size += len(text)
            if size >= MAX_PASSAGE_CHARACTERS:
                yield from flush(line_number)
    yield from flush(line_number)


def passages_of_text_file(path: Path, with_pages: bool) -> Iterator[tuple[str, str]]:
    """Yield the paragraphs of a text file, read line by line; the file is closed when the last one is taken."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        yield from passages_by_paragraph(handle, with_pages)


def passages_by_row(path: Path, delimiter: str) -> Iterator[tuple[str, str]]:
    """Yield (pointer, text) for each data row of a delimited table; the text is 'column name: value' for every filled cell."""
    with open(path, encoding="utf-8", errors="replace", newline="") as handle:
        reader = csv.reader(handle, delimiter=delimiter)
        header = next(reader, None)
        if header is None:
            return
        for row_number, row in enumerate(reader, start=2):
            cells = [f"{name}: {value}" for name, value in zip(header, row) if value.strip()]
            if cells:
                yield f"row {row_number}", " | ".join(cells)[: MAX_PASSAGE_CHARACTERS * 4]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(CHUNK_BYTES)
            if not block:
                return digest.hexdigest()
            digest.update(block)


def open_index(index_path: Path) -> sqlite3.Connection:
    index_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(index_path)
    connection.execute("create table if not exists documents (id integer primary key, corpus text, path text, sha256 text, kind text, passage_count integer, added_at text)")
    connection.execute("create virtual table if not exists passages using fts5(body, original unindexed, document_id unindexed, locator unindexed, tokenize='porter unicode61')")
    return connection


def add_file(connection: sqlite3.Connection, corpus: str, path: Path, kind: str, delimiter: str, replace: bool, shown_path: str) -> str:
    """Index one file. Returns a line that says what happened."""
    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        return f"refused | larger than {MAX_FILE_BYTES} bytes | {shown_path}"
    digest = sha256_file(path)
    earlier = connection.execute("select id, sha256 from documents where corpus = ? and path = ?", (corpus, shown_path)).fetchone()
    if earlier is not None:
        if earlier[1] == digest:
            return f"unchanged | already indexed with the same content | {shown_path}"
        if not replace:
            return f"refused | indexed before with other content; pass --replace to index it anew | {shown_path}"
        connection.execute("delete from passages where document_id = ?", (earlier[0],))
        connection.execute("delete from documents where id = ?", (earlier[0],))
    source: Iterator[tuple[str, str]] = passages_by_row(path, delimiter) if kind == "rows" else passages_of_text_file(path, kind == "pages")
    cursor = connection.execute("insert into documents (corpus, path, sha256, kind, passage_count, added_at) values (?, ?, ?, ?, 0, ?)", (corpus, shown_path, digest, kind, dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    document_id = cursor.lastrowid
    count = 0
    batch: list[tuple[str, str, int, str]] = []
    for locator, text in source:
        batch.append((prepare_text(text), text, document_id, locator))
        count += 1
        if count > MAX_PASSAGES_PER_FILE:
            connection.rollback()
            return f"refused | more than {MAX_PASSAGES_PER_FILE} passages | {shown_path}"
        if len(batch) >= INSERT_BATCH:
            connection.executemany("insert into passages (body, original, document_id, locator) values (?, ?, ?, ?)", batch)
            batch = []
    if batch:
        connection.executemany("insert into passages (body, original, document_id, locator) values (?, ?, ?, ?)", batch)
    connection.execute("update documents set passage_count = ? where id = ?", (count, document_id))
    connection.commit()
    return f"indexed | {count} passages | {size} bytes | sha256 {digest[:16]} | {shown_path}"


def run_query(connection: sqlite3.Connection, corpus: str, tokens: list[str], mode: str, top: int) -> list[dict]:
    """Return the top passages for the tokens, best first. The score is BM25 with the sign turned, so that higher is better."""
    if not tokens:
        return []
    expression = match_expression(tokens, mode)
    sql = (
        "select -bm25(passages) as score, documents.corpus, documents.path, passages.locator, passages.original "
        "from passages join documents on documents.id = passages.document_id "
        "where passages match ? " + ("" if corpus == "all" else "and documents.corpus = ? ") +
        "order by bm25(passages), documents.path, passages.rowid limit ?"
    )
    parameters: tuple = (expression, top) if corpus == "all" else (expression, corpus, top)
    return [
        {"score": row[0], "corpus": row[1], "path": row[2], "locator": row[3], "text": row[4]}
        for row in connection.execute(sql, parameters)
    ]


def snippet(text: str, tokens: list[str]) -> str:
    """Cut a passage down to SNIPPET_CHARACTERS around the first query word found in it."""
    flat = " ".join(text.split())
    if len(flat) <= SNIPPET_CHARACTERS:
        return flat
    lowered = flat.lower()
    positions = [lowered.find(token.lower()) for token in tokens if lowered.find(token.lower()) >= 0]
    start = max(0, (min(positions) if positions else 0) - SNIPPET_CHARACTERS // 4)
    piece = flat[start:start + SNIPPET_CHARACTERS]
    return ("..." if start else "") + piece + ("..." if start + SNIPPET_CHARACTERS < len(flat) else "")


def log_entry(corpus: str, mode: str, words: list[str], hits: list[dict], tokens: list[str]) -> str:
    lines = [f"## {dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | corpus: {corpus} | mode: {mode} | query: {' '.join(words)}", ""]
    if not hits:
        lines.append("No passage holds the query's words.")
    for rank, hit in enumerate(hits, start=1):
        lines.append(f"{rank}. score {hit['score']:.4f} | `{hit['path']}` | {hit['locator']} | {snippet(hit['text'], tokens)}")
    return "\n".join(lines) + "\n\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Keyword search with BM25 ranking over passages of local text files.")
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--log-file", type=Path, default=DEFAULT_LOG)
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="index a text file")
    add.add_argument("--corpus", required=True)
    add.add_argument("--file", required=True, type=Path)
    add.add_argument("--kind", choices=("paragraphs", "pages", "rows"), default="paragraphs", help="'pages' is 'paragraphs' with the page number in every pointer, for text whose pages are divided by form feeds; 'rows' is a delimited table with a header line")
    add.add_argument("--delimiter", choices=("TAB", "COMMA"), default="TAB")
    add.add_argument("--replace", action="store_true", help="index the file anew although it was indexed before with other content")
    query = commands.add_parser("query", help="rank passages for a few words")
    query.add_argument("--corpus", default="all")
    query.add_argument("--mode", choices=("any", "all", "phrase"), default="any")
    query.add_argument("--top", type=int, default=10)
    query.add_argument("--no-log", action="store_true")
    query.add_argument("words", nargs="+")
    commands.add_parser("list", help="list what is indexed")
    arguments = parser.parse_args()

    connection = open_index(arguments.index)
    try:
        if arguments.command == "add":
            path = arguments.file.resolve()
            if not path.is_file():
                print(f"no such file | {arguments.file}")
                return 2
            try:
                shown = str(path.relative_to(HERE.parent))
            except ValueError:
                shown = str(path)
            print(add_file(connection, arguments.corpus, path, arguments.kind, "\t" if arguments.delimiter == "TAB" else ",", arguments.replace, shown))
            return 0
        if arguments.command == "list":
            rows = connection.execute("select corpus, path, kind, passage_count, substr(sha256, 1, 16), added_at from documents order by corpus, path").fetchall()
            print(f"documents | {len(rows)}")
            for row in rows:
                print(" | ".join(str(cell) for cell in row))
            return 0
        tokens = query_tokens(arguments.words)
        hits = run_query(connection, arguments.corpus, tokens, arguments.mode, max(1, min(arguments.top, 200)))
        print(f"query | {' '.join(arguments.words)} | mode {arguments.mode} | corpus {arguments.corpus} | hits shown {len(hits)}")
        for rank, hit in enumerate(hits, start=1):
            print(f"{rank} | score {hit['score']:.4f} | {hit['corpus']} | {hit['path']} | {hit['locator']} | {snippet(hit['text'], tokens)}")
        if not arguments.no_log:
            if not arguments.log_file.exists():
                arguments.log_file.write_text("# Query log\n\nWritten by `Source search/search_text.py`: one entry per query, with the passages it ranked highest. The score is BM25 with the sign turned: higher is better. Not edited by hand.\n\n", encoding="utf-8")
            with open(arguments.log_file, "a", encoding="utf-8") as handle:
                handle.write(log_entry(arguments.corpus, arguments.mode, arguments.words, hits, tokens))
        return 0
    finally:
        connection.close()


if __name__ == "__main__":
    sys.exit(main())
