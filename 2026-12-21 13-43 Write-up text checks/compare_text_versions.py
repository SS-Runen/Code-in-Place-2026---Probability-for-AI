"""Checks a proposed version of a Markdown text against the version it was made from, line by line, for the kinds of change that a reviewer of a hand-written text must see.

Four subcommands. The first three only read and print; `replace` writes one new file and never overwrites a file. Every file read must be at most MAX_BYTES (20,000,000 bytes) long, so that memory stays bounded.

compare OLD NEW
  --expect-lines N        the number of lines both versions must have (a line added or removed would shift every later line).
  --insert-only RANGES    lines in which the original words must all stay, in the same order: the word and punctuation tokens of the old line must appear in the new line with only insertions between them (difflib opcodes on the tokens: "equal" and "insert" only; any "replace" or "delete" is reported with its tokens).
  --identical RANGES      lines that must be byte-identical.
  --numbers-kept RANGES   lines whose numbers must stay: the multiset of number tokens (with a leading sign, if any) of the old line must equal that of the new line; the removed and added numbers are reported.
  --mathtext              parse every $...$ span of the new version with matplotlib's mathtext parser and report the spans it refuses.
  For every line it also reports: whether the line changed, a rise in the count of curly quotes, and an odd count of "$" signs.
  RANGES is a comma-separated list of line numbers and ranges, counted from 1, e.g. "1-30" or "32-60,62".

concordance FILE --words W1,W2,... [--lines RANGES] [--around K]
  every use of each word (any word that starts with it, case-insensitive, at a word boundary) in the given lines, with its line number, its character column and K words on each side, in the order of the text. Used to check a table of the uses of a word against the text.

changes OLD NEW [--lines RANGES] [--context K]
  for each line that differs, each change in the order of the line: "insert", "delete" or "replace", the old text and the new text as they stand in the lines (with their spacing), and the K tokens of the new line before the change. Used to read every change without reading whole lines.

replace OLD NEW --pairs PAIRS.json
  applies a list of exact-text replacements, in their order, to the text of OLD and writes the result to NEW, which must not exist yet. PAIRS.json holds a JSON list of objects {"old": "...", "new": "..."}. Each "old" text must occur exactly once in the text as it stands when its replacement is applied (counted without overlaps); when any of them does not, every such pair is reported and nothing is written. The text is read and written byte-faithfully (no change of line ends).

Exit status: 0 when no check fails, 1 when a check fails, 2 on wrong arguments or unreadable files.
"""

import argparse
import collections
import difflib
import json
import os
import re
import sys

MAX_BYTES = 20_000_000
TOKEN_PATTERN = re.compile(r"\w+|[^\w\s]")
NUMBER_PATTERN = re.compile(r"[+\-\u2212]?\d+(?:[.,]\d+)*")
CURLY_QUOTES = "\u201c\u201d\u2018\u2019"


def parse_line_ranges(spec):
    """Returns the set of line numbers named by a spec such as "1-30,32,40-41". Pure."""
    numbers = set()
    if not spec:
        return numbers
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            first, last = part.split("-", 1)
            first, last = int(first), int(last)
            if first < 1 or last < first:
                raise ValueError(f"bad line range: {part}")
            numbers.update(range(first, last + 1))
        else:
            value = int(part)
            if value < 1:
                raise ValueError(f"bad line number: {part}")
            numbers.add(value)
    return numbers


def word_and_punctuation_tokens(line):
    """Returns the word tokens and the single punctuation characters of a line, in order; white space is dropped. Pure."""
    return TOKEN_PATTERN.findall(line)


def non_insertion_changes(old_line, new_line):
    """Returns the changes from old_line to new_line that are not insertions: a list of (opcode, old tokens, new tokens) for every difflib opcode other than "equal" and "insert". An empty list means every token of old_line is still in new_line, in the same order. Pure."""
    old_tokens = word_and_punctuation_tokens(old_line)
    new_tokens = word_and_punctuation_tokens(new_line)
    matcher = difflib.SequenceMatcher(a=old_tokens, b=new_tokens, autojunk=False)
    changes = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag in ("equal", "insert"):
            continue
        changes.append((tag, old_tokens[i1:i2], new_tokens[j1:j2]))
    return changes


def token_spans(line):
    """Returns the (start, end) character spans of the word and punctuation tokens of a line. Pure."""
    return [(match.start(), match.end()) for match in TOKEN_PATTERN.finditer(line)]


def line_changes(old_line, new_line, context):
    """Returns the changes from old_line to new_line as (opcode, old text, new text, context before), where the texts are the stretches of the lines that the changed tokens cover (with their spacing) and the context is the text of the `context` tokens of the new line before the change. Pure."""
    old_spans = token_spans(old_line)
    new_spans = token_spans(new_line)
    old_tokens = [old_line[start:end] for start, end in old_spans]
    new_tokens = [new_line[start:end] for start, end in new_spans]
    matcher = difflib.SequenceMatcher(a=old_tokens, b=new_tokens, autojunk=False)

    def stretch(line, spans, first, last):
        if first >= last:
            return ""
        return line[spans[first][0]:spans[last - 1][1]]

    changes = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        before = stretch(new_line, new_spans, max(0, j1 - context), j1) if context else ""
        changes.append((tag, stretch(old_line, old_spans, i1, i2), stretch(new_line, new_spans, j1, j2), before))
    return changes


def number_tokens(line):
    """Returns the multiset (Counter) of the number tokens of a line, each with its leading sign if it has one. Pure."""
    return collections.Counter(NUMBER_PATTERN.findall(line))


def number_differences(old_line, new_line):
    """Returns (removed, added): the number tokens of old_line missing from new_line and those new in new_line, as sorted lists with repeats. Pure."""
    old_numbers = number_tokens(old_line)
    new_numbers = number_tokens(new_line)
    removed = sorted((old_numbers - new_numbers).elements())
    added = sorted((new_numbers - old_numbers).elements())
    return removed, added


def curly_quote_count(line):
    """Returns the number of curly quotation marks in a line. Pure."""
    return sum(line.count(mark) for mark in CURLY_QUOTES)


def math_spans(line):
    """Returns the contents of the $...$ spans of a line, pairing the "$" signs from the left; an unpaired last "$" is ignored here (the odd count is reported separately). Pure."""
    positions = [index for index, character in enumerate(line) if character == "$"]
    spans = []
    for first, second in zip(positions[0::2], positions[1::2]):
        spans.append(line[first + 1:second])
    return spans


def mathtext_problems(spans, parse):
    """Returns (span, error text) for each span that `parse` refuses; `parse` takes the span with its "$" signs and raises on a refusal. Pure as long as `parse` is."""
    problems = []
    for span in spans:
        try:
            parse("$" + span + "$")
        except Exception as error:  # the parser raises several types (ValueError, ParseFatalException)
            problems.append((span, f"{type(error).__name__}: {error}"))
    return problems


def compare_versions(old_lines, new_lines, insert_only, identical, numbers_kept, parse=None):
    """Compares two lists of lines and returns a dict of findings (lists of tuples, each starting with the line number). Lines named in a range but missing from either version are reported under "missing_lines". Pure as long as `parse` is."""
    findings = {
        "changed_lines": [],
        "missing_lines": [],
        "insert_only_failures": [],
        "identical_failures": [],
        "numbers_kept_failures": [],
        "curly_quote_rises": [],
        "odd_dollar_counts": [],
        "mathtext_failures": [],
    }
    longest = max(len(old_lines), len(new_lines))
    for number in range(1, longest + 1):
        old_line = old_lines[number - 1] if number <= len(old_lines) else None
        new_line = new_lines[number - 1] if number <= len(new_lines) else None
        if old_line is None or new_line is None:
            if number in insert_only or number in identical or number in numbers_kept:
                findings["missing_lines"].append((number,))
            continue
        if old_line != new_line:
            findings["changed_lines"].append((number,))
        if number in identical and old_line != new_line:
            findings["identical_failures"].append((number,))
        if number in insert_only:
            changes = non_insertion_changes(old_line, new_line)
            if changes:
                findings["insert_only_failures"].append((number, changes))
        if number in numbers_kept:
            removed, added = number_differences(old_line, new_line)
            if removed or added:
                findings["numbers_kept_failures"].append((number, removed, added))
        if curly_quote_count(new_line) > curly_quote_count(old_line):
            findings["curly_quote_rises"].append((number, curly_quote_count(old_line), curly_quote_count(new_line)))
        if new_line.count("$") % 2:
            findings["odd_dollar_counts"].append((number, new_line.count("$")))
        if parse is not None:
            for span, error in mathtext_problems(math_spans(new_line), parse):
                findings["mathtext_failures"].append((number, span, error))
    return findings


def concordance(lines, words, line_numbers, around):
    """Returns, in the order of the text, (word, line number, column, context) for every use of each word in the given lines: a use is a token that starts with the word, case-insensitive, at a word boundary; the context is the white-space-delimited chunk that holds the use (the use in capitals) and `around` chunks on each side. Pure."""
    patterns = [(word, re.compile(r"\b" + re.escape(word) + r"\w*", re.IGNORECASE)) for word in words]
    uses = []
    for number, line in enumerate(lines, 1):
        if line_numbers and number not in line_numbers:
            continue
        for word, pattern in patterns:
            for match in pattern.finditer(line):
                head = re.search(r"\S*$", line[:match.start()]).group(0)
                tail = re.match(r"\S*", line[match.end():]).group(0)
                chunk = head + match.group(0).upper() + tail
                before = line[:match.start() - len(head)].split()[-around:] if around else []
                after = line[match.end() + len(tail):].split()[:around] if around else []
                context = " ".join(before + [chunk] + after)
                uses.append((match.start(), word, number, context))
    uses.sort(key=lambda use: (use[2], use[0]))
    return [(word, number, column + 1, context) for column, word, number, context in uses]


def apply_replacements(text, pairs):
    """Applies each (old, new) pair, in order, to the text; each old text must occur exactly once (counted without overlaps) in the text as it stands when its pair is applied. Returns (new text, problems), where a problem is (pair number counted from 1, number of occurrences, the first 80 characters of the old text); a pair with a problem is skipped. Pure."""
    problems = []
    for index, (old, new) in enumerate(pairs, 1):
        count = text.count(old) if old else 0
        if count != 1:
            problems.append((index, count, old[:80]))
            continue
        text = text.replace(old, new, 1)
    return text, problems


def read_text(path):
    """Reads a UTF-8 text file of at most MAX_BYTES bytes, byte-faithfully (line ends unchanged), and returns its text."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"{path} has {size} bytes, more than the limit of {MAX_BYTES}")
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def read_lines(path):
    """Reads a UTF-8 text file of at most MAX_BYTES bytes and returns its lines without line ends."""
    return read_text(path).splitlines()


def mathtext_parser():
    """Returns a function that parses one $...$ expression with matplotlib's mathtext and raises on a refusal."""
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.mathtext import MathTextParser
    parser = MathTextParser("path")
    return lambda text: parser.parse(text, dpi=72)


def print_compare(findings, old_count, new_count, expected):
    """Prints the findings as labelled lines; returns True when no check failed."""
    failed = False
    print(f"lines_old\t{old_count}")
    print(f"lines_new\t{new_count}")
    if expected is not None:
        ok = old_count == expected and new_count == expected
        failed |= not ok
        print(f"expected_lines\t{expected}\t{'ok' if ok else 'FAIL'}")
    print("changed_lines\t" + ",".join(str(item[0]) for item in findings["changed_lines"]))
    for key in ("missing_lines", "insert_only_failures", "identical_failures", "numbers_kept_failures", "curly_quote_rises", "odd_dollar_counts", "mathtext_failures"):
        items = findings[key]
        failed |= bool(items)
        print(f"{key}\t{len(items)}")
        for item in items:
            print("  " + "\t".join(str(part) for part in item))
    print(f"result\t{'FAIL' if failed else 'ok'}")
    return not failed


def main(argv=None):
    parser = argparse.ArgumentParser(description="Checks a proposed version of a Markdown text against its original, or lists the uses of words.")
    sub = parser.add_subparsers(dest="command", required=True)
    compare = sub.add_parser("compare")
    compare.add_argument("old")
    compare.add_argument("new")
    compare.add_argument("--expect-lines", type=int)
    compare.add_argument("--insert-only", default="")
    compare.add_argument("--identical", default="")
    compare.add_argument("--numbers-kept", default="")
    compare.add_argument("--mathtext", action="store_true")
    conc = sub.add_parser("concordance")
    conc.add_argument("file")
    conc.add_argument("--words", required=True)
    conc.add_argument("--lines", default="")
    conc.add_argument("--around", type=int, default=6)
    chg = sub.add_parser("changes")
    chg.add_argument("old")
    chg.add_argument("new")
    chg.add_argument("--lines", default="")
    chg.add_argument("--context", type=int, default=4)
    rep = sub.add_parser("replace")
    rep.add_argument("old")
    rep.add_argument("new")
    rep.add_argument("--pairs", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "replace":
            if os.path.exists(args.new):
                print(f"refused\t{args.new} exists; replace writes only a new file", file=sys.stderr)
                return 2
            text = read_text(args.old)
            raw_pairs = json.loads(read_text(args.pairs))
            if not isinstance(raw_pairs, list) or not all(isinstance(item, dict) and isinstance(item.get("old"), str) and isinstance(item.get("new"), str) for item in raw_pairs):
                raise ValueError("the pairs file must hold a JSON list of objects with the text fields \"old\" and \"new\"")
            pairs = [(item["old"], item["new"]) for item in raw_pairs]
            new_text, problems = apply_replacements(text, pairs)
            print(f"pairs\t{len(pairs)}")
            print(f"problems\t{len(problems)}")
            for index, count, head in problems:
                print(f"  pair {index}\toccurrences {count}\t{head}")
            if problems:
                print("result\tFAIL (nothing written)")
                return 1
            with open(args.new, "x", encoding="utf-8", newline="") as handle:
                handle.write(new_text)
            print(f"written\t{args.new}")
            print("result\tok")
            return 0
        if args.command == "changes":
            old_lines = read_lines(args.old)
            new_lines = read_lines(args.new)
            wanted = parse_line_ranges(args.lines)
            for number in range(1, min(len(old_lines), len(new_lines)) + 1):
                if wanted and number not in wanted:
                    continue
                if old_lines[number - 1] == new_lines[number - 1]:
                    continue
                changes = line_changes(old_lines[number - 1], new_lines[number - 1], args.context)
                print(f"line\t{number}\tchanges\t{len(changes)}")
                for index, (tag, old_text, new_text, before) in enumerate(changes, 1):
                    print(f"  {number}.{index}\t{tag}\tafter: ...{before}")
                    if old_text:
                        print(f"    old: {old_text}")
                    if new_text:
                        print(f"    new: {new_text}")
            return 0
        if args.command == "compare":
            old_lines = read_lines(args.old)
            new_lines = read_lines(args.new)
            findings = compare_versions(
                old_lines,
                new_lines,
                parse_line_ranges(args.insert_only),
                parse_line_ranges(args.identical),
                parse_line_ranges(args.numbers_kept),
                mathtext_parser() if args.mathtext else None,
            )
            return 0 if print_compare(findings, len(old_lines), len(new_lines), args.expect_lines) else 1
        lines = read_lines(args.file)
        words = [word.strip() for word in args.words.split(",") if word.strip()]
        uses = concordance(lines, words, parse_line_ranges(args.lines), args.around)
        counts = collections.Counter(use[0] for use in uses)
        for word in words:
            print(f"count\t{word}\t{counts.get(word, 0)}")
        for word, number, column, context in uses:
            print(f"{word}\tL{number}\tc{column}\t{context}")
        return 0
    except (OSError, ValueError) as error:
        print(f"error\t{error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
