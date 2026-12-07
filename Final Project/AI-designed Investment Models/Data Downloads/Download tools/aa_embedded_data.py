"""Reads the data that a page of artificialanalysis.ai carries inside itself, so that model results need not be read off charts by eye.

Written by the AI (Claude Fable 5.2) on 2026-12-07 for its side task on delegating work to agents and scripts.

Such a page holds its chart data as text pieces in calls of the form self.__next_f.push([1,"..."]). The program joins these pieces and reads JSON values out of the joined text.

Usage:

    python -I -B aa_embedded_data.py arrays <body file>
        lists every place in the joined text where a named JSON array of objects begins ("name":[{...), with the number of objects and the keys of its first object.

    python -I -B aa_embedded_data.py dump <body file> --array <name> [--occurrence N] [--where key=text] [--fields a,b.c,d]
        prints the objects of the N-th array of that name (default: the first), one JSON object per line.
        --where keeps the objects whose value under key contains the text (case ignored); the key may be a path such as creator.name.
        --fields keeps only these keys or paths; without it the whole object is printed.

Printed output: data lines only, and a last line with counts.

Memory: the body is read whole; a body larger than MOST_BYTES_READ is refused, so memory use is bounded.
"""
import argparse
import json
import re
import sys
from pathlib import Path

MOST_BYTES_READ = 40_000_000
PUSH_PATTERN = re.compile(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)')
NAMED_ARRAY_OF_OBJECTS_PATTERN = re.compile(r'"([A-Za-z_][A-Za-z0-9_]*)":\[\{')


def joined_text_of_page(page_text):
    """Returns the text pieces of all self.__next_f.push([1,"..."]) calls of a page, decoded and joined in their order. Pure function."""
    pieces = []
    for match in PUSH_PATTERN.finditer(page_text):
        try:
            pieces.append(json.loads(match.group(1)))
        except json.JSONDecodeError:
            continue
    return "".join(pieces)


def named_arrays(joined):
    """Yields (name, position of the array's opening bracket, list of objects) for every named JSON array of objects that can be read whole. Pure function."""
    decoder = json.JSONDecoder()
    for match in NAMED_ARRAY_OF_OBJECTS_PATTERN.finditer(joined):
        start = match.end() - 2
        try:
            value, _end = decoder.raw_decode(joined, start)
        except json.JSONDecodeError:
            continue
        if isinstance(value, list) and value and all(isinstance(item, dict) for item in value):
            yield match.group(1), start, value


def value_at_path(item, path):
    """Returns the value under a key or a dotted path such as creator.name, or None when a step is missing. Pure function."""
    value = item
    for step in path.split("."):
        if isinstance(value, dict) and step in value:
            value = value[step]
        else:
            return None
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description="Reads the embedded data of a page of artificialanalysis.ai.")
    parser.add_argument("command", choices=["arrays", "dump"])
    parser.add_argument("body")
    parser.add_argument("--array", default="")
    parser.add_argument("--occurrence", type=int, default=1)
    parser.add_argument("--where", default="")
    parser.add_argument("--fields", default="")
    arguments = parser.parse_args(argv)

    body_path = Path(arguments.body)
    if body_path.stat().st_size > MOST_BYTES_READ:
        print(f"stopped\tthe body has more than {MOST_BYTES_READ} bytes", file=sys.stderr)
        return 2
    joined = joined_text_of_page(body_path.read_text(encoding="utf-8", errors="replace"))

    if arguments.command == "arrays":
        count = 0
        for name, start, value in named_arrays(joined):
            count += 1
            print(f"{name}\tposition {start}\t{len(value)} objects\tkeys of the first: {', '.join(list(value[0].keys())[:60])}")
        print(f"joined_text_characters\t{len(joined)}\tarrays_found\t{count}")
        return 0

    if not arguments.array:
        print("stopped\t--array is needed", file=sys.stderr)
        return 2
    seen = 0
    for name, _start, value in named_arrays(joined):
        if name != arguments.array:
            continue
        seen += 1
        if seen != arguments.occurrence:
            continue
        where_key, _, where_text = arguments.where.partition("=")
        fields = [field.strip() for field in arguments.fields.split(",") if field.strip()]
        printed = 0
        for item in value:
            if arguments.where:
                found = value_at_path(item, where_key)
                if found is None or where_text.lower() not in str(found).lower():
                    continue
            shown = {field: value_at_path(item, field) for field in fields} if fields else item
            print(json.dumps(shown, ensure_ascii=False))
            printed += 1
        print(f"objects_in_array\t{len(value)}\tobjects_printed\t{printed}")
        return 0
    print(f"stopped\tno array named {arguments.array} with occurrence {arguments.occurrence}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
