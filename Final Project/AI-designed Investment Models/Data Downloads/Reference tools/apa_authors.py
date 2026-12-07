"""Writes the author element of an APA (7th edition) reference from a saved record, so that long author lists are not typed by hand.

Written by the AI (Claude Fable 5.2) on 2026-12-07. Turning a list of names into "Family, G. M." form is a rote step, so a program does it by fixed steps. The program writes no file.

Records it reads (the body files kept by fetch_pages.py):
- "datacite": the answer of https://api.datacite.org/dois/<doi>. A creator with familyName and givenName is a person; one without is taken as a group and written as it stands.
- "cff": a CITATION.cff file of a repository. Only the list under the top-level key "authors:" is read: an item with family-names is a person, an item with name is a group.
- "arxiv": the answer of the arXiv API (Atom). A name is split at its last space: the last word is taken as the family name. This is wrong for family names of more than one word, so the output of this kind must be checked by eye; the program prints a warning line for it.

Rules applied (American Psychological Association, "Elements of reference list entries", read on 2026-12-07 at https://apastyle.apa.org/style-grammar-guidelines/references/elements-list-entry): family name, then the initials of the given names, each with a period; a hyphenated given name keeps its hyphen ("Ze-Min" becomes "Z.-M."); up to 20 authors are all listed, with "&" before the last; with 21 or more authors the first 19 are listed, then an ellipsis without "&", then the last author.

Usage:

    python -I -B apa_authors.py datacite|cff|arxiv <body file> [--entry N]
        --entry N: for "arxiv", the N-th entry of the answer (default 1).

Printed output: one line "authors_counted", one line "author_element", and for "arxiv" one line "warning".

Memory: a body larger than MOST_BYTES_READ is refused.
"""
import argparse
import json
import sys
import xml.etree.ElementTree as ElementTree
from pathlib import Path

MOST_BYTES_READ = 5_000_000
ATOM = {"a": "http://www.w3.org/2005/Atom"}


def initials_of(given_names):
    """Returns the initials of given names: "Mike A." -> "M. A.", "Ze-Min" -> "Z.-M.", "E. Kelly" -> "E. K.". Pure function."""
    parts = []
    for word in given_names.split():
        pieces = [piece for piece in word.split("-") if piece]
        if pieces:
            parts.append("-".join(piece[0].upper() + "." for piece in pieces))
    return " ".join(parts)


def person(family, given):
    """Returns "Family, G. M." for a person, or the family name alone when there is no given name. Pure function."""
    family = " ".join(family.split())
    initials = initials_of(given)
    return f"{family}, {initials}" if initials else family


def author_element(names):
    """Joins names that are already in reference form into the author element of an APA reference. Pure function."""
    if not names:
        return ""
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]}, & {names[1]}"
    if len(names) <= 20:
        return ", ".join(names[:-1]) + f", & {names[-1]}"
    return ", ".join(names[:19]) + f", . . . {names[-1]}"


def names_of_datacite(text):
    """Returns the creators of a DataCite record in reference form. Pure function."""
    names = []
    for creator in json.loads(text)["data"]["attributes"]["creators"]:
        if creator.get("familyName") and creator.get("givenName"):
            names.append(person(creator["familyName"], creator["givenName"]))
        else:
            names.append(" ".join(str(creator.get("name", "")).split()))
    return names


def names_of_cff(text):
    """Returns the authors of the top-level "authors:" list of a CITATION.cff file in reference form. Pure function."""
    names = []
    inside = False
    current = None

    def close(item):
        if item is None:
            return
        if item.get("family-names"):
            names.append(person(item["family-names"], item.get("given-names", "")))
        elif item.get("name"):
            names.append(item["name"])

    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            close(current)
            current = None
            inside = line.strip() == "authors:"
            continue
        if not inside:
            continue
        stripped = line.strip()
        if stripped.startswith("- "):
            close(current)
            current = {}
            stripped = stripped[2:].strip()
        if current is None or ":" not in stripped:
            continue
        key, _, value = stripped.partition(":")
        current[key.strip()] = value.strip().strip('"').strip("'")
    close(current)
    return names


def names_of_arxiv(text, entry_number):
    """Returns the authors of the N-th entry of an arXiv API answer in reference form, splitting each name at its last space. Pure function."""
    entries = ElementTree.fromstring(text).findall("a:entry", ATOM)
    names = []
    for author in entries[entry_number - 1].findall("a:author", ATOM):
        words = " ".join(author.find("a:name", ATOM).text.split()).split(" ")
        names.append(person(words[-1], " ".join(words[:-1])))
    return names


def main(argv=None):
    parser = argparse.ArgumentParser(description="Prints the author element of an APA reference from a saved record. Writes no file.")
    parser.add_argument("kind", choices=["datacite", "cff", "arxiv"])
    parser.add_argument("body")
    parser.add_argument("--entry", type=int, default=1)
    arguments = parser.parse_args(argv)
    path = Path(arguments.body)
    if path.stat().st_size > MOST_BYTES_READ:
        print(f"stopped\tthe body has more than {MOST_BYTES_READ} bytes", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")
    if arguments.kind == "datacite":
        names = names_of_datacite(text)
    elif arguments.kind == "cff":
        names = names_of_cff(text)
    else:
        names = names_of_arxiv(text, arguments.entry)
    print(f"authors_counted\t{len(names)}")
    print(f"author_element\t{author_element(names)}")
    if arguments.kind == "arxiv":
        print("warning\teach name was split at its last space; check family names of more than one word by eye")
    return 0


if __name__ == "__main__":
    sys.exit(main())
