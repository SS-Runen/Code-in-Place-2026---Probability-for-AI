"""Turns the pages that fetch_pages.py kept into plain text, so that they can be read and searched without a browser.

Written by the AI (Claude Fable 5.2) on 2026-12-07 for its side task on delegating work to agents and scripts. Taking the text out of a page is a rote step, so a program does it by fixed steps.

For each folder "<fetched folder>/<key>" that holds a file "body", and for which "<text folder>/<key>.txt" does not exist yet (it never overwrites), the program writes:
- "<text folder>/<key>.txt": the text of the body;
- for a web page also "<text folder>/<key>.page-details.json": what the page says about itself (title, meta tags, canonical address, JSON-LD blocks, the first heading).

How the text is made, by the kind of body:
- a PDF (the body begins with "%PDF"): the program /usr/bin/pdftotext with -layout;
- a web page (the body holds "<html" or "<!doctype html" near its start): the text between the tags. Left out: scripts, styles, drawings and templates. A formula written in MathML is given by its "alttext". Table cells are separated by " | ", and each table row, paragraph, heading, list item and line break starts a new line. Runs of spaces become one space, and empty lines are dropped;
- anything else (Markdown, plain text, JSON, XML): copied as it is, read as UTF-8.

Usage:

    python -I -B pages_to_text.py --fetched-folder "<folder>" --text-folder "<folder>" [--only-keys key1,key2]

Printed output: one line per key: the key, a tab, the kind, the number of characters of text written, or "skipped" with the reason. Last line: counts.

Memory: a body larger than MOST_BYTES_READ is skipped. A web page is read in pieces of PIECE_IN_CHARACTERS; the text made from it is held in memory, so memory use is bounded by MOST_BYTES_READ.
"""
import argparse
import html.parser
import json
import subprocess
import sys
from pathlib import Path

MOST_BYTES_READ = 40_000_000
PIECE_IN_CHARACTERS = 65_536
SECONDS_BEFORE_GIVING_UP_ON_A_PDF = 300
TAGS_LEFT_OUT = {"script", "style", "svg", "template", "noscript", "head"}
TAGS_THAT_START_A_LINE = {"p", "div", "section", "article", "header", "footer", "main", "aside", "nav", "h1", "h2", "h3", "h4", "h5", "h6", "li", "ul", "ol", "tr", "table", "blockquote", "pre", "figure", "figcaption", "dt", "dd", "br", "hr", "caption", "thead", "tbody", "title"}
TAGS_OF_TABLE_CELLS = {"td", "th"}
TAGS_WITHOUT_END = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
META_NAMES_KEPT_BEGIN_WITH = ("citation_", "dc.", "dcterms.", "og:", "article:", "twitter:title", "twitter:description")
META_NAMES_KEPT_EXACT = {"author", "description", "date", "robots"}


class PageReader(html.parser.HTMLParser):
    """Collects the text of a web page and what the page says about itself. Feed it the page in pieces, then read `text()` and `details`."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pieces = []
        self.depth_left_out = 0
        self.depth_math = 0
        self.inside_json_ld = False
        self.json_ld_pieces = []
        self.inside_title = False
        self.inside_first_heading = False
        self.details = {"title": "", "first_heading": "", "canonical": "", "meta": [], "json_ld": []}

    def handle_starttag(self, tag, attributes):
        attribute = dict(attributes)
        if tag == "meta":
            name = (attribute.get("name") or attribute.get("property") or "").strip()
            lowered = name.lower()
            if name and (lowered in META_NAMES_KEPT_EXACT or lowered.startswith(META_NAMES_KEPT_BEGIN_WITH)):
                self.details["meta"].append([name, attribute.get("content") or ""])
            return
        if tag == "link":
            if (attribute.get("rel") or "").lower() == "canonical" and not self.details["canonical"]:
                self.details["canonical"] = attribute.get("href") or ""
            return
        if tag == "title" and not self.details["title"]:
            self.inside_title = True
            return
        if tag == "script" and (attribute.get("type") or "").lower() == "application/ld+json":
            self.inside_json_ld = True
            self.json_ld_pieces = []
            return
        if tag == "body":
            # A page may leave out the end tag of its head; the text of the body is kept in any case.
            self.depth_left_out = 0
            return
        if tag in TAGS_LEFT_OUT:
            if tag not in TAGS_WITHOUT_END:
                self.depth_left_out += 1
            return
        if self.depth_left_out:
            return
        if tag == "math":
            if self.depth_math == 0:
                self.pieces.append(" " + (attribute.get("alttext") or "") + " ")
            self.depth_math += 1
            return
        if self.depth_math:
            return
        if tag == "h1" and not self.details["first_heading"]:
            self.inside_first_heading = True
        if tag in TAGS_THAT_START_A_LINE:
            self.pieces.append("\n")

    def handle_endtag(self, tag):
        if tag == "title":
            self.inside_title = False
            return
        if tag == "script" and self.inside_json_ld:
            self.inside_json_ld = False
            self.details["json_ld"].append("".join(self.json_ld_pieces))
            return
        if tag in TAGS_LEFT_OUT:
            if self.depth_left_out:
                self.depth_left_out -= 1
            return
        if self.depth_left_out:
            return
        if tag == "math":
            if self.depth_math:
                self.depth_math -= 1
            return
        if self.depth_math:
            return
        if tag == "h1":
            self.inside_first_heading = False
        if tag in TAGS_OF_TABLE_CELLS:
            self.pieces.append(" | ")
        elif tag in TAGS_THAT_START_A_LINE:
            self.pieces.append("\n")

    def handle_data(self, data):
        if self.inside_json_ld:
            self.json_ld_pieces.append(data)
            return
        if self.inside_title:
            self.details["title"] += data
            return
        if self.depth_left_out or self.depth_math:
            return
        if self.inside_first_heading:
            self.details["first_heading"] += data
        self.pieces.append(data)

    def text(self):
        return tidy_text("".join(self.pieces))


def tidy_text(text):
    """Returns the text with runs of spaces and tabs as one space, spaces at the ends of lines dropped, and empty lines dropped. Pure function."""
    lines = []
    for line in text.split("\n"):
        cleaned = " ".join(line.split())
        if cleaned and cleaned != "|":
            lines.append(cleaned)
    return "\n".join(lines) + ("\n" if lines else "")


def text_and_details_of_web_page(pieces):
    """Returns (text, details) for a web page given as an iterable of text pieces. Pure function."""
    reader = PageReader()
    for piece in pieces:
        reader.feed(piece)
    reader.close()
    details = dict(reader.details)
    details["title"] = " ".join(details["title"].split())
    details["first_heading"] = " ".join(details["first_heading"].split())
    return reader.text(), details


def kind_of_body(first_bytes):
    """Returns "pdf", "web page" or "other text" from the first bytes of a body. Pure function."""
    if first_bytes.startswith(b"%PDF"):
        return "pdf"
    lowered = first_bytes[:4096].lower()
    if b"<html" in lowered or b"<!doctype html" in lowered:
        return "web page"
    return "other text"


def pieces_of_text_file(path):
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as handle:
        while True:
            piece = handle.read(PIECE_IN_CHARACTERS)
            if not piece:
                return
            yield piece


def main(argv=None):
    parser = argparse.ArgumentParser(description="Writes the text of fetched pages. It never overwrites a text file.")
    parser.add_argument("--fetched-folder", required=True)
    parser.add_argument("--text-folder", required=True)
    parser.add_argument("--only-keys", default="")
    arguments = parser.parse_args(argv)

    fetched_folder = Path(arguments.fetched_folder)
    text_folder = Path(arguments.text_folder)
    only_keys = {key.strip() for key in arguments.only_keys.split(",") if key.strip()}
    if not fetched_folder.is_dir() or not text_folder.is_dir():
        print("stopped\tthe fetched folder or the text folder does not exist", file=sys.stderr)
        return 2

    counts = {"written": 0, "skipped": 0}
    for folder in sorted(path for path in fetched_folder.iterdir() if path.is_dir()):
        key = folder.name
        if only_keys and key not in only_keys:
            continue
        body_path = folder / "body"
        text_path = text_folder / f"{key}.txt"
        if not body_path.is_file():
            counts["skipped"] += 1
            print(f"{key}\tskipped\tno body file")
            continue
        if text_path.exists():
            counts["skipped"] += 1
            print(f"{key}\tskipped\tthe text file exists")
            continue
        size = body_path.stat().st_size
        if size > MOST_BYTES_READ:
            counts["skipped"] += 1
            print(f"{key}\tskipped\tthe body has {size} bytes, more than {MOST_BYTES_READ}")
            continue
        with open(body_path, "rb") as body:
            kind = kind_of_body(body.read(8192))
        if kind == "pdf":
            try:
                done = subprocess.run(["/usr/bin/pdftotext", "-layout", str(body_path), "-"], capture_output=True, timeout=SECONDS_BEFORE_GIVING_UP_ON_A_PDF)
            except (OSError, subprocess.SubprocessError) as error:
                counts["skipped"] += 1
                print(f"{key}\tskipped\tpdftotext did not run: {error}")
                continue
            if done.returncode != 0:
                counts["skipped"] += 1
                print(f"{key}\tskipped\tpdftotext ended with code {done.returncode}")
                continue
            text = done.stdout.decode("utf-8", errors="replace")
        elif kind == "web page":
            text, details = text_and_details_of_web_page(pieces_of_text_file(body_path))
            with open(text_folder / f"{key}.page-details.json", "x", encoding="utf-8") as handle:
                json.dump(details, handle, ensure_ascii=False, indent=1)
        else:
            text = "".join(pieces_of_text_file(body_path))
        with open(text_path, "x", encoding="utf-8", newline="") as handle:
            handle.write(text)
        counts["written"] += 1
        print(f"{key}\t{kind}\t{len(text)} characters")
    print(f"count_written\t{counts['written']}\tcount_skipped\t{counts['skipped']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
