"""Finds passages in text files by fixed steps, without a language model: either every place where an exact phrase stands ("exact"), or the passages that rank highest for a query under BM25 ("ranked").

Written by the AI (Claude Fable 5.2) on 2026-12-07. Finding where a text says something is a search step that a program can do; reading the passages found and judging them stays with the reader. The program writes no file. Changed by the AI (Claude Opus 5.5) on 2026-12-21 at the student's order: nothing in a folder named Secrets is read (section "Folders named Secrets" below).

BM25 is a lexical ranking: it scores a passage by the query words it holds, counts a rare word for more than a common one, and corrects for passage length. It knows no synonyms: a passage that says the same in other words is not found, so try the words the source itself is likely to use. The score of a passage P for a query with the distinct words w is the sum over w of

    idf(w) * tf(w, P) * (k1 + 1) / (tf(w, P) + k1 * (1 - b + b * length(P) / average_length))

with tf(w, P) the number of times w stands in P, length(P) the number of words of P, average_length the mean number of words of all passages read, and idf(w) = ln(1 + (N - n(w) + 0.5) / (n(w) + 0.5)), where N is the number of passages read and n(w) the number of passages that hold w. k1 (default 1.2) and b (default 0.75) are the two parameters of BM25. This idf form is never negative. The formula is written here from the AI's trained knowledge of the Okapi BM25 ranking function; the test program checks the code against a value calculated by hand from this formula.

A word is a run of the letters a to z and the digits 0 to 9 after the text is put into lower case; every other character separates words. A passage is a run of whole lines of one file: lines are added until the passage holds at least --passage-chars characters, and a line that starts with "#" (a Markdown heading) starts a new passage.

Usage:

    python -I -B find_passages.py exact <phrase> <file or folder> [...] [--ignore-case] [--around CHARS] [--most N] [--suffixes .txt,.md]
        prints, for each place where the phrase stands within one line: file, line number, the nearest line above that starts with "#", and the text CHARS characters before and after (default 200). Prints at most N places (default 40) and counts all.

    python -I -B find_passages.py ranked <query> <file or folder> [...] [--top K] [--passage-chars CHARS] [--show CHARS] [--k1 X] [--b X] [--suffixes .txt,.md]
        prints the K passages with the highest BM25 score (default 8): rank, score, file, first and last line, the nearest heading above, and the first CHARS characters of the passage (default 700). A passage that holds no word of the query is never listed.

    From a folder, the files below it whose names end with one of the suffixes are read (default .txt and .md), in the order of their paths, except what lies in a folder named Secrets.

Folders named Secrets (added on 2026-12-21, after a helper agent had searched the whole project folder with this program; log entry 343): the program leaves out every path that lies in a folder named Secrets, in any letter case ("Secrets", "secrets", "SECRETS"; a name that only contains the word, such as "MySecrets", does not count), and asks the file system nothing about any name inside such a folder.
    - Below a folder that it searches, it never enters such a folder (os.walk with the folder pruned), so it neither lists nor counts what is inside; it counts the folders it left out (folders_left_out_named_secrets). Links to folders are not followed there.
    - A path in which any name, the last one included, is Secrets is left out (paths_left_out_inside_secrets). The path is first checked as written, without asking the file system anything; then its links are resolved one name at a time, and the resolution stops as soon as it reaches a folder named Secrets, so no name below such a folder is looked up (where_the_path_leads). This is done for each path given on the command line before anything else is asked about it, and for each file found below a folder before it is opened.
    - A path whose links go on beyond MOST_LINKS_FOLLOWED links (a loop of links) is not read and is counted in paths_that_are_no_file.
    - What it cannot see: a file of a Secrets folder that also has a name outside every such folder (a hard link, or the folder mounted a second time elsewhere) is read like any other file.

Exit code 0: done. 2: stopped, because a limit below was reached; nothing after the limit was searched.

Printed output: data lines and, last, lines with counts.

Memory: a file larger than MOST_BYTES_OF_A_FILE is skipped and counted, so no line is longer than that. At most MOST_FILES_READ files are read; a folder below which more than MOST_FILES_READ files with a suffix are found stops the program before any file of that folder is read, so the list of files stays bounded. "ranked" keeps one small record for each passage that holds a query word, at most MOST_CANDIDATE_PASSAGES_KEPT, and reads the text of the K best passages a second time; it keeps no other text.
"""
import argparse
import heapq
import math
import os
import re
import sys
from pathlib import Path

MOST_BYTES_OF_A_FILE = 20_000_000
MOST_FILES_READ = 5_000
MOST_CANDIDATE_PASSAGES_KEPT = 200_000
WORD_PATTERN = re.compile(r"[a-z0-9]+")
SECRETS_FOLDER_NAME = "secrets"
MOST_LINKS_FOLLOWED = 40


def words_of(text):
    """Returns the words of a text in order: runs of a to z and 0 to 9 of the text in lower case. Pure function."""
    return WORD_PATTERN.findall(text.lower())


def inverse_document_frequency(passage_count, passages_with_word):
    """Returns ln(1 + (N - n + 0.5) / (n + 0.5)). Pure function."""
    return math.log(1.0 + (passage_count - passages_with_word + 0.5) / (passages_with_word + 0.5))


def bm25_score(term_frequencies, passage_length, average_length, passages_with_each_word, passage_count, k1, b):
    """Returns the BM25 score of one passage. term_frequencies and passages_with_each_word are sequences in the same order, one item for each distinct word of the query. Pure function."""
    score = 0.0
    for term_frequency, passages_with_word in zip(term_frequencies, passages_with_each_word):
        if term_frequency == 0:
            continue
        length_part = k1 * (1.0 - b + b * passage_length / average_length) if average_length > 0 else k1
        score += inverse_document_frequency(passage_count, passages_with_word) * term_frequency * (k1 + 1.0) / (term_frequency + length_part)
    return score


def new_counts():
    """Returns the counters that both commands print, all at 0. Pure function."""
    return {"files_read": 0, "files_skipped_as_too_large": 0, "paths_that_are_no_file": 0, "folders_left_out_named_secrets": 0, "paths_left_out_inside_secrets": 0}


def names_a_secrets_folder(names):
    """Returns True when one of the names is "Secrets" in any letter case; a name that only contains the word, such as "MySecrets", does not count. Pure function."""
    return any(name.lower() == SECRETS_FOLDER_NAME for name in names)


def where_the_path_leads(path, most_links=None):
    """Returns "secrets" when a name of the path, the last one included, is Secrets in any letter case (names_a_secrets_folder), as written or with its links resolved; "endless" when its links go on beyond most_links links (default MOST_LINKS_FOLLOWED; a loop of links); "clear" otherwise. The path is first checked as written, without asking the file system anything. Then its links are resolved one name at a time, from the root for an absolute path and from the working folder otherwise: os.path.islink (one os.lstat) says whether a name is a link, os.readlink reads the target of a link, and ".." goes up from the part resolved so far. The resolution stops with "secrets" as soon as the part resolved so far holds a folder named Secrets, so no name below such a folder is ever looked up. A name that cannot be looked up (missing, or no permission) is kept as written. Never lists a folder and never reads the content of a file."""
    most_links = MOST_LINKS_FOLLOWED if most_links is None else most_links
    if names_a_secrets_folder(Path(path).parts):
        return "secrets"
    text = os.fspath(path)
    resolved = Path("/") if os.path.isabs(text) else Path(os.getcwd())
    pending = [part for part in reversed(text.split("/")) if part not in ("", ".")]
    links = 0
    while not names_a_secrets_folder(resolved.parts):
        if not pending:
            return "clear"
        name = pending.pop()
        if name == "..":
            resolved = resolved.parent
            continue
        candidate = resolved / name
        try:
            target = os.readlink(candidate) if os.path.islink(candidate) else None
        except OSError:
            target = None
        if target is None:
            resolved = candidate
            continue
        links += 1
        if links > most_links:
            return "endless"
        if os.path.isabs(target):
            resolved = Path("/")
        pending.extend(part for part in reversed(target.split("/")) if part not in ("", "."))
    return "secrets"


def path_is_clear(path, counts):
    """Returns True when where_the_path_leads gives "clear". Otherwise adds 1 to counts["paths_left_out_inside_secrets"] ("secrets") or to counts["paths_that_are_no_file"] ("endless") and returns False."""
    verdict = where_the_path_leads(path)
    if verdict == "secrets":
        counts["paths_left_out_inside_secrets"] += 1
    elif verdict == "endless":
        counts["paths_that_are_no_file"] += 1
    return verdict == "clear"


def files_below(folder, suffixes, counts):
    """Returns, sorted by path, the entries below the folder that are no folders and whose names end with one of the suffixes. Never enters a folder named Secrets (in any letter case) and adds 1 to counts["folders_left_out_named_secrets"] for each such folder it meets; does not follow links to folders. Raises RuntimeError when more than MOST_FILES_READ such entries are found, so the list stays bounded."""
    found = []
    for top, folder_names, file_names in os.walk(folder, followlinks=False):
        kept = []
        for name in folder_names:
            if names_a_secrets_folder((name,)):
                counts["folders_left_out_named_secrets"] += 1
            else:
                kept.append(name)
        folder_names[:] = kept
        for name in file_names:
            if name.endswith(suffixes):
                found.append(Path(top) / name)
                if len(found) > MOST_FILES_READ:
                    raise RuntimeError("more files than this program reads")
    return sorted(found)


def files_to_read(paths, suffixes, counts):
    """Yields the files named by the paths, and from a folder the files below it with one of the suffixes (files_below), in the order of their paths. Asks path_is_clear about each path given here before anything else is asked about it, and about each file found below a folder before it is opened; a path that is not clear is left out and counted there. Skips a file larger than MOST_BYTES_OF_A_FILE and adds to counts["files_skipped_as_too_large"]. Raises RuntimeError when more than MOST_FILES_READ files would be read."""
    seen = 0
    for path_text in paths:
        path = Path(path_text)
        if not path_is_clear(path, counts):
            continue
        candidates = files_below(path, suffixes, counts) if path.is_dir() else [path]
        for candidate in candidates:
            if candidate is not path and not path_is_clear(candidate, counts):
                continue
            if not candidate.is_file():
                counts["paths_that_are_no_file"] += 1
                continue
            if candidate.stat().st_size > MOST_BYTES_OF_A_FILE:
                counts["files_skipped_as_too_large"] += 1
                continue
            seen += 1
            if seen > MOST_FILES_READ:
                raise RuntimeError("more files than this program reads")
            counts["files_read"] += 1
            yield candidate


def passages_of_lines(lines, passage_characters):
    """Yields (first_line_number, last_line_number, heading_above, text) for the passages of one file, given its lines in order. heading_above is the last line starting with "#" at or before the passage's first line, "" when there is none. Line numbers start at 1. Pure function of its arguments."""
    heading = ""
    first = 0
    parts = []
    size = 0
    heading_of_passage = ""
    number = 0
    for number, line in enumerate(lines, start=1):
        stripped = line.rstrip("\n")
        if stripped.startswith("#"):
            if parts:
                yield first, number - 1, heading_of_passage, "\n".join(parts)
                parts, size = [], 0
            heading = stripped
        if not parts:
            first = number
            heading_of_passage = heading
        parts.append(stripped)
        size += len(stripped)
        if size >= passage_characters:
            yield first, number, heading_of_passage, "\n".join(parts)
            parts, size = [], 0
    if parts:
        yield first, number, heading_of_passage, "\n".join(parts)


def open_text(path):
    return open(path, "r", encoding="utf-8", errors="replace")


def run_exact(arguments):
    counts = new_counts()
    phrase = arguments.phrase.lower() if arguments.ignore_case else arguments.phrase
    if not phrase:
        print("stopped\tthe phrase is empty")
        return 2
    places = 0
    try:
        for path in files_to_read(arguments.paths, tuple(arguments.suffixes.split(",")), counts):
            heading = ""
            with open_text(path) as handle:
                for number, line in enumerate(handle, start=1):
                    line = line.rstrip("\n")
                    if line.startswith("#"):
                        heading = line
                    searched = line.lower() if arguments.ignore_case else line
                    start = searched.find(phrase)
                    while start != -1:
                        places += 1
                        if places <= arguments.most:
                            window = line[max(0, start - arguments.around): start + len(phrase) + arguments.around]
                            print(f"=== place {places} | {path.name} | line {number} | heading above: {heading[:120] or 'none'} ===")
                            print(window)
                        start = searched.find(phrase, start + len(phrase))
    except RuntimeError as problem:
        print(f"stopped\t{problem}")
        return 2
    for name, value in counts.items():
        print(f"{name}\t{value}")
    print(f"places_found\t{places}")
    print(f"places_printed\t{min(places, arguments.most)}")
    return 0


def run_ranked(arguments):
    counts = new_counts()
    query_words = list(dict.fromkeys(words_of(arguments.query)))
    if not query_words:
        print("stopped\tthe query holds no word")
        return 2
    position_of_word = {word: position for position, word in enumerate(query_words)}
    passages_with_each_word = [0] * len(query_words)
    passage_count = 0
    total_length = 0
    candidates = []
    files = []
    try:
        for path in files_to_read(arguments.paths, tuple(arguments.suffixes.split(",")), counts):
            files.append(path)
            with open_text(path) as handle:
                for first, last, heading, text in passages_of_lines(handle, arguments.passage_chars):
                    passage_words = words_of(text)
                    passage_count += 1
                    total_length += len(passage_words)
                    term_frequencies = [0] * len(query_words)
                    for word in passage_words:
                        position = position_of_word.get(word)
                        if position is not None:
                            term_frequencies[position] += 1
                    if not any(term_frequencies):
                        continue
                    for position, term_frequency in enumerate(term_frequencies):
                        if term_frequency:
                            passages_with_each_word[position] += 1
                    if len(candidates) >= MOST_CANDIDATE_PASSAGES_KEPT:
                        raise RuntimeError("more passages hold a query word than this program keeps; use a narrower query or fewer files")
                    candidates.append((len(files) - 1, first, last, heading[:120], len(passage_words), tuple(term_frequencies)))
    except RuntimeError as problem:
        print(f"stopped\t{problem}")
        return 2
    average_length = total_length / passage_count if passage_count else 0.0
    scored = ((bm25_score(candidate[5], candidate[4], average_length, passages_with_each_word, passage_count, arguments.k1, arguments.b), -index) for index, candidate in enumerate(candidates))
    best = heapq.nlargest(max(arguments.top, 0), scored)
    wanted = {}
    for rank, (score, negative_index) in enumerate(best, start=1):
        file_index, first, last, heading, _, _ = candidates[-negative_index]
        wanted.setdefault(file_index, []).append((first, last, rank, score, heading))
    shown = {}
    for file_index, ranges in wanted.items():
        with open_text(files[file_index]) as handle:
            for number, line in enumerate(handle, start=1):
                for first, last, rank, _, _ in ranges:
                    if first <= number <= last and len(shown.get(rank, "")) < arguments.show:
                        shown[rank] = (shown.get(rank, "") + line.rstrip("\n") + "\n")[: arguments.show]
    for rank, (score, negative_index) in enumerate(best, start=1):
        file_index, first, last, heading, _, _ = candidates[-negative_index]
        print(f"=== rank {rank} | score {score:.4f} | {files[file_index].name} | lines {first} to {last} | heading above: {heading or 'none'} ===")
        print(shown.get(rank, "").rstrip("\n"))
    for name, value in counts.items():
        print(f"{name}\t{value}")
    print(f"passages_read\t{passage_count}")
    print(f"passages_with_a_query_word\t{len(candidates)}")
    for word, passages_with_word in zip(query_words, passages_with_each_word):
        print(f"passages_with_the_word\t{word}\t{passages_with_word}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Finds an exact phrase, or the passages ranked highest by BM25, in text files. Writes no file.")
    commands = parser.add_subparsers(dest="command", required=True)
    exact = commands.add_parser("exact")
    exact.add_argument("phrase")
    exact.add_argument("paths", nargs="+")
    exact.add_argument("--ignore-case", action="store_true")
    exact.add_argument("--around", type=int, default=200)
    exact.add_argument("--most", type=int, default=40)
    exact.add_argument("--suffixes", default=".txt,.md")
    ranked = commands.add_parser("ranked")
    ranked.add_argument("query")
    ranked.add_argument("paths", nargs="+")
    ranked.add_argument("--top", type=int, default=8)
    ranked.add_argument("--passage-chars", type=int, default=1200)
    ranked.add_argument("--show", type=int, default=700)
    ranked.add_argument("--k1", type=float, default=1.2)
    ranked.add_argument("--b", type=float, default=0.75)
    ranked.add_argument("--suffixes", default=".txt,.md")
    arguments = parser.parse_args(argv)
    if arguments.command == "exact":
        return run_exact(arguments)
    return run_ranked(arguments)


if __name__ == "__main__":
    sys.exit(main())
