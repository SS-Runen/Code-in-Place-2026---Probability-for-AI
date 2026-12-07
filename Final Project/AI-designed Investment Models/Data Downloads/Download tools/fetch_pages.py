"""Fetches the web addresses of a list, once each, and keeps what came back together with a record of each request.

Written by the AI (Claude Fable 5.2) on 2026-12-07 for its side task on delegating work to agents and scripts. Fetching a page is a rote step, so a program does it by fixed steps.

Input: a tab-separated list with a header line and the columns key, address, what.

For each line of the list, in the order of the list, the program:
1. skips the line when "<output folder>/<key>" already exists (it never overwrites an earlier download) and prints "skipped";
2. waits so that requests to the same host are at least PAUSE_IN_SECONDS apart (PAUSE_FOR_ARXIV_API_IN_SECONDS for export.arxiv.org);
3. sends one GET request with a plain client name, no cookies and no personal data, and follows at most 8 redirects;
4. writes the body of the answer to "<output folder>/<key>/body" piece by piece and stops at MOST_BYTES_KEPT;
5. appends one line to the record file: key, address, final address, HTTP status, content type, bytes kept, whether the body was cut, sha256 of the bytes kept, clock time of the request, error text.

A page that answers with an error status (403, 404, ...) is recorded with that status and its body is kept too, so that a refusal can be told from a missing page.

Usage:

    python -I -B fetch_pages.py --list "<list.tsv>" --output-folder "<folder>" --record "<record.tsv>" [--only-keys key1,key2]

Printed output: one line per address: the key, a tab, and "fetched", "skipped" or "failed", then status and bytes. Last line: counts.

Memory: the body is read and written in pieces of PIECE_IN_BYTES; nothing larger is held.
"""
import argparse
import csv
import datetime
import hashlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CLIENT_NAME = "research-reader/1.0"
SECONDS_BEFORE_GIVING_UP = 60
MOST_BYTES_KEPT = 40_000_000
PIECE_IN_BYTES = 65_536
PAUSE_IN_SECONDS = 1.5
PAUSE_FOR_ARXIV_API_IN_SECONDS = 3.5
MOST_REDIRECTS = 8
RECORD_COLUMNS = ["key", "address", "final_address", "http_status", "content_type", "bytes_kept", "body_was_cut", "sha256_of_bytes_kept", "requested_at", "error"]
CLOCK_FORMAT = "%Y-%m-%d %H:%M:%S %z"


class RedirectsLimited(urllib.request.HTTPRedirectHandler):
    max_redirections = MOST_REDIRECTS


def pause_for_host(host):
    """Returns the least number of seconds between two requests to this host. Pure function."""
    return PAUSE_FOR_ARXIV_API_IN_SECONDS if host == "export.arxiv.org" else PAUSE_IN_SECONDS


def seconds_still_to_wait(now, last_request_to_host, pause):
    """Returns how long to wait before the next request to a host: 0 when the host was not asked before (last_request_to_host is None) or the pause has passed. Pure function."""
    if last_request_to_host is None:
        return 0.0
    return max(0.0, pause - (now - last_request_to_host))


def key_is_safe(key):
    """True when the key can be used as a folder name inside the output folder without leaving it. Pure function."""
    return bool(key) and key not in (".", "..") and "/" not in key and "\\" not in key and "\x00" not in key


def record_line(values):
    """Returns one tab-separated line of the record for a dictionary with the RECORD_COLUMNS; tabs and line breaks inside a value become spaces. Pure function."""
    return "\t".join(" ".join(str(values.get(column, "")).split()) for column in RECORD_COLUMNS) + "\n"


def lines_of_list(path):
    """Yields (key, address, what) for each line of the tab-separated list after its header."""
    with open(path, "r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            yield (row.get("key") or "").strip(), (row.get("address") or "").strip(), (row.get("what") or "").strip()


def fetch_one(address, folder):
    """Sends one GET request. When an answer comes, creates `folder` and writes the body to "<folder>/body" piece by piece; when no answer comes, no folder is created, so the address can be asked again later. Returns a dictionary with final_address, http_status, content_type, bytes_kept, body_was_cut, sha256_of_bytes_kept, error."""
    result = {"final_address": "", "http_status": "", "content_type": "", "bytes_kept": 0, "body_was_cut": "no", "sha256_of_bytes_kept": "", "error": ""}
    opener = urllib.request.build_opener(RedirectsLimited)
    request = urllib.request.Request(address, headers={"User-Agent": CLIENT_NAME, "Accept": "*/*", "Accept-Encoding": "identity"})
    try:
        try:
            answer = opener.open(request, timeout=SECONDS_BEFORE_GIVING_UP)
        except urllib.error.HTTPError as http_error:
            answer = http_error
        with answer:
            result["final_address"] = answer.geturl()
            result["http_status"] = answer.status if hasattr(answer, "status") else answer.code
            result["content_type"] = answer.headers.get("Content-Type", "")
            digest = hashlib.sha256()
            folder.mkdir()
            with open(folder / "body", "xb") as body:
                while True:
                    room = MOST_BYTES_KEPT - result["bytes_kept"]
                    if room <= 0:
                        if answer.read(1):
                            result["body_was_cut"] = "yes"
                        break
                    piece = answer.read(min(PIECE_IN_BYTES, room))
                    if not piece:
                        break
                    body.write(piece)
                    digest.update(piece)
                    result["bytes_kept"] += len(piece)
            result["sha256_of_bytes_kept"] = digest.hexdigest()
    except (urllib.error.URLError, OSError, ValueError) as error:
        result["error"] = f"{type(error).__name__}: {error}"
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description="Fetches each address of a list once and records what came back. It never overwrites a download.")
    parser.add_argument("--list", required=True)
    parser.add_argument("--output-folder", required=True)
    parser.add_argument("--record", required=True)
    parser.add_argument("--only-keys", default="")
    arguments = parser.parse_args(argv)

    output_folder = Path(arguments.output_folder)
    record_path = Path(arguments.record)
    only_keys = {key.strip() for key in arguments.only_keys.split(",") if key.strip()}
    if not output_folder.is_dir():
        print(f"stopped\tthere is no folder {output_folder}", file=sys.stderr)
        return 2
    if not record_path.exists():
        with open(record_path, "x", encoding="utf-8", newline="") as record:
            record.write("\t".join(RECORD_COLUMNS) + "\n")

    last_request_to_host = {}
    counts = {"fetched": 0, "skipped": 0, "failed": 0}
    for key, address, _what in lines_of_list(arguments.list):
        if only_keys and key not in only_keys:
            continue
        if not key_is_safe(key) or not address.startswith(("https://", "http://")):
            counts["failed"] += 1
            print(f"{key}\tfailed\tthe key or the address of this line cannot be used")
            continue
        folder = output_folder / key
        if folder.exists():
            counts["skipped"] += 1
            print(f"{key}\tskipped\ta folder of this key exists")
            continue
        host = urllib.parse.urlsplit(address).netloc
        time.sleep(seconds_still_to_wait(time.monotonic(), last_request_to_host.get(host), pause_for_host(host)))
        requested_at = datetime.datetime.now().astimezone().strftime(CLOCK_FORMAT)
        result = fetch_one(address, folder)
        last_request_to_host[host] = time.monotonic()
        values = dict(result, key=key, address=address, requested_at=requested_at)
        with open(record_path, "a", encoding="utf-8", newline="") as record:
            record.write(record_line(values))
        if result["error"]:
            counts["failed"] += 1
            print(f"{key}\tfailed\t{result['error']}")
        else:
            counts["fetched"] += 1
            print(f"{key}\tfetched\tstatus {result['http_status']}\t{result['bytes_kept']} bytes\tcut {result['body_was_cut']}")
    print(f"count_fetched\t{counts['fetched']}\tcount_skipped\t{counts['skipped']}\tcount_failed\t{counts['failed']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
