#!/usr/bin/env python3
"""The download gate: the one program that puts files into "Data downloads".

Written by the AI (Claude Fable 5.2) on 2026-11-25 for the variant "AI-designed Investment Models".

The student permitted downloads without asking "provided they are not executable nor contain any
vectors for malware like programs or scripts in PDFs and macros in document files" (decision record,
entry 18). This program is how that condition is kept:

  1. A file is fetched only from a host on the list TRUSTED_HOST_SUFFIXES (the publisher's own site or
     an established repository). This limit is the AI's own. A redirect to another host is refused.
  2. Its size is read first. At least RESERVE_FREE_BYTES of the disk must stay free after the download.
  3. It lands in a new, empty folder under "Data downloads/_incoming".
  4. It is screened by the type found in its CONTENT, not by its name. Only kinds on a short list pass:
     plain text (CSV, TSV, JSON, XML, TXT), PDF without JavaScript, embedded files, launch actions or
     rich media, Office files of the zipped kind without macro parts, archives whose listing is clean,
     PNG, JPEG and GIF pictures. Everything else fails, also kinds that are merely unknown.
  5. A file that passes is moved to its source's folder, set read-only, and written into
     "Download manifest.md" and "originals.sha256". An existing file is never overwritten.
  6. A file that fails stays unopened in the waiting folder. Nothing is deleted.
  7. No request for price information goes to a price provider (the hosts tiingo.com and alphavantage.co and their subdomains) while
     `Price collection settings.tsv` does not say state open; nor does a redirect lead to one. Added 2026-12-02 by the AI (Claude Opus 5.5) at the student's
     answer of 16:17:19, "Yes, guard the gate" (decision record, entry 527). The file is read by `General tools/price_collection_switch.py`, by the same rules
     as in `General tools/run_pipeline.py` and `General tools/price_collection.py`; an absent or invalid file counts as closed. Other hosts are not affected.
     Narrowed at the student's message of 16:27:58 (entry 529): the providers' lists of symbols (Tiingo's supported_tickers.zip, Alpha Vantage's LISTING_STATUS)
     pass; every other request to a provider counts as price information, also a kind not named, so an unknown kind stays blocked.
  8. While `Heavy collection settings.tsv` does not say state open, no file larger than its row "largest file while closed" (100,000,000 bytes as written)
     is taken from any host: a larger stated size is refused before the download, and a download without a stated size is stopped once more bytes arrive
     (the partial file stays in the waiting folder; nothing is deleted). An absent or invalid file keeps the bound of 100,000,000 bytes. Added 2026-12-02 by
     the AI (Claude Opus 5.5) at the student's answers of entry 530. The bound only lowers --max-bytes, never raises it.

Commands (run with: python -I -B download_gate.py ...):

    screen FILE [FILE ...]          print the verdict for files that are already on disk; changes nothing
    fetch --url URL --source NAME   fetch one file, screen it, and accept it or leave it waiting
    unpack --archive FILE           unpack an accepted ZIP or GZIP file into a folder beside it, screening every member
    verify                          hash every accepted file again and compare with originals.sha256; warns, stops nothing

Output: labels and data only. The rules are explained here and in section 4 of the approved plan.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import importlib.util
import os
import re
import shutil
import stat
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib
from dataclasses import dataclass, field
from pathlib import Path

VARIANT_FOLDER = Path(__file__).resolve().parent.parent
DOWNLOADS = VARIANT_FOLDER / "Data downloads"
INCOMING = DOWNLOADS / "_incoming"
MANIFEST = DOWNLOADS / "Download manifest.md"
HASH_LIST = DOWNLOADS / "originals.sha256"

RESERVE_FREE_BYTES = 3 * 1024**3
DEFAULT_MAX_BYTES = 200 * 1024**2
CHUNK_BYTES = 1024**2
MAX_ARCHIVE_MEMBERS = 100_000
MAX_COMPRESSION_RATIO = 200
MAX_TEXT_SAMPLE_BYTES = 64 * 1024
MAX_PDF_BYTES = 150 * 1024**2
MAX_PDF_STREAM_BYTES = 20 * 1024**2
TOOL_TIMEOUT_SECONDS = 60
NETWORK_TIMEOUT_SECONDS = 60
USER_AGENT = "Mozilla/5.0 (compatible; course-project download gate)"

# The publisher's own site or an established repository. A host passes if it equals an entry or ends with "." + entry.
TRUSTED_HOST_SUFFIXES = (
    "sec.gov", "stlouisfed.org", "bea.gov", "bls.gov", "census.gov", "federalreserve.gov", "treasury.gov", "fdic.gov",
    "worldbank.org", "imf.org", "oecd.org", "bis.org", "europa.eu", "un.org",
    "abs.gov.au", "statcan.gc.ca", "ons.gov.uk", "psa.gov.ph", "bsp.gov.ph",
    "dartmouth.edu", "yale.edu", "nyu.edu", "nber.org", "db.nomics.world",
    "stooq.com", "tiingo.com", "alphavantage.co",
    "sqlite.org", "scikit-learn.org", "otexts.com", "xbrl.org", "fasb.org", "ifrs.org",
)
# Hosts that ask automated clients to name a contact. The gate refuses them until the person gives one with --contact.
HOSTS_THAT_ASK_FOR_A_CONTACT = ("sec.gov",)
# The switch of the price collection (rule 7; added 2026-12-02, entry 527).
SETTINGS_FOLDER = VARIANT_FOLDER   # the folder of `Price collection settings.tsv`; another folder only in tests
SWITCH_MODULE = "price_collection_switch"   # `General tools/price_collection_switch.py`

REFUSED_NAME_ENDINGS = (
    ".exe", ".dll", ".so", ".dylib", ".msi", ".apk", ".deb", ".rpm", ".dmg", ".iso", ".app", ".scr", ".com", ".lnk", ".hta", ".wsf",
    ".jar", ".class", ".py", ".pyc", ".sh", ".bash", ".zsh", ".js", ".mjs", ".vbs", ".ps1", ".bat", ".cmd", ".pl", ".php", ".rb", ".lua",
    ".xlsm", ".xltm", ".xlsb", ".xlam", ".docm", ".dotm", ".pptm", ".potm", ".ppsm",
)
MACRO_MEMBER_MARKS = ("vbaproject.bin", "vbadata.xml", "/macrosheets/", "/activex/", "/embeddings/", "/oleobject")
PDF_FAILING_NAMES = (b"/JavaScript", b"/JS", b"/Launch", b"/EmbeddedFile", b"/RichMedia")
PDF_NOTED_NAMES = (b"/OpenAction", b"/AA", b"/XFA")


@dataclass
class Verdict:
    passed: bool
    kind: str
    reasons: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def line(self) -> str:
        detail = "; ".join(self.reasons) if self.reasons else "-"
        notes = "; ".join(self.notes) if self.notes else "-"
        return f"{'passes' if self.passed else 'FAILS'} | {self.kind} | reasons: {detail} | notes: {notes}"


def host_is_trusted(host: str, suffixes: tuple[str, ...] = TRUSTED_HOST_SUFFIXES) -> bool:
    """True if the host equals a listed name or is a subdomain of one. 'notsec.gov.evil.com' is not trusted."""
    host = host.lower().rstrip(".")
    return any(host == suffix or host.endswith("." + suffix) for suffix in suffixes)


def host_asks_for_contact(host: str, hosts: tuple[str, ...] = HOSTS_THAT_ASK_FOR_A_CONTACT) -> bool:
    return host_is_trusted(host, hosts)


def collection_switch():
    """`General tools/price_collection_switch.py`, loaded by its path once per process (under `python -I` this folder is not on the module path). Rule 7."""
    if SWITCH_MODULE not in sys.modules:
        spec = importlib.util.spec_from_file_location(SWITCH_MODULE, Path(__file__).resolve().parent / f"{SWITCH_MODULE}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[SWITCH_MODULE] = module
        spec.loader.exec_module(module)
    return sys.modules[SWITCH_MODULE]


def price_provider_refusal(address: str) -> str | None:
    """Rule 7: None if the address does not ask a price provider for price information (a list of symbols passes, entry 529), or if `Price collection settings.tsv`
    in SETTINGS_FOLDER says open; otherwise one line on why the price collection counts as closed, beginning with "closed". The file is read at each call."""
    switch = collection_switch()
    if not switch.is_price_information_request(address):
        return None
    settings, problems = switch.price_settings(SETTINGS_FOLDER)
    return None if switch.price_collection_state(settings, problems) == "open" else switch.price_state_text(settings, problems)


def heavy_collection_bound() -> tuple[int | None, str]:
    """Rule 8: (None, text) while `Heavy collection settings.tsv` in SETTINGS_FOLDER says open; otherwise (the largest file in bytes the gate takes, text).
    The file is read at each call."""
    switch = collection_switch()
    settings, problems = switch.heavy_settings(SETTINGS_FOLDER)
    return switch.heavy_byte_bound(settings, problems), switch.heavy_state_text(settings, problems)


def room_decision(free_bytes: int, needed_bytes: int, reserve_bytes: int = RESERVE_FREE_BYTES) -> tuple[bool, int]:
    """Return (fits, bytes left free after the download). It fits when the reserve stays free."""
    left = free_bytes - needed_bytes
    return left >= reserve_bytes, left


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(CHUNK_BYTES)
            if not block:
                return digest.hexdigest()
            digest.update(block)


def safe_file_name(name: str) -> str:
    """Keep letters, digits, space, dot, dash, underscore and brackets; everything else becomes an underscore."""
    cleaned = re.sub(r"[^A-Za-z0-9 ._()\-]", "_", name).strip(" .")
    return cleaned or "unnamed"


def count_name_tokens(data: bytes, name: bytes) -> int:
    """Count a PDF name such as /JS where it stands as a whole name, not as the start of a longer one."""
    return len(re.findall(re.escape(name) + rb"(?![A-Za-z0-9+_\-.#])", data))


def first_control_byte(path: Path) -> int | None:
    """Read the whole file in blocks. Returns the position of the first byte that plain text does not hold, or None.

    Plain text here means: no zero byte and no control byte other than tab, line feed, form feed and carriage return.
    """
    position = 0
    with open(path, "rb") as handle:
        while True:
            block = handle.read(CHUNK_BYTES)
            if not block:
                return None
            found = re.search(rb"[\x00-\x08\x0b\x0e-\x1f]", block)
            if found:
                return position + found.start()
            position += len(block)


def count_pdf_names(data: bytes, names: tuple[bytes, ...]) -> dict[bytes, int]:
    """Count each PDF name in the raw bytes and inside every stream that zlib can unpack (object streams among them).

    A stream is unpacked up to MAX_PDF_STREAM_BYTES; a stream that zlib cannot read is skipped.
    """
    counts = {name: count_name_tokens(data, name) for name in names}
    for found in re.finditer(rb"stream\r?\n(.*?)endstream", data, flags=re.DOTALL):
        try:
            unpacked = zlib.decompressobj().decompress(found.group(1), MAX_PDF_STREAM_BYTES)
        except zlib.error:
            continue
        for name in names:
            counts[name] += count_name_tokens(unpacked, name)
    return counts


def screen_pdf(path: Path) -> Verdict:
    verdict = Verdict(True, "PDF")
    if path.stat().st_size > MAX_PDF_BYTES:
        return Verdict(False, "PDF", [f"larger than {MAX_PDF_BYTES} bytes, the most this gate screens in one piece"])
    try:
        javascript = subprocess.run(["pdfinfo", "-js", str(path)], capture_output=True, timeout=TOOL_TIMEOUT_SECONDS)
        embedded = subprocess.run(["pdfdetach", "-list", str(path)], capture_output=True, timeout=TOOL_TIMEOUT_SECONDS)
    except (OSError, subprocess.TimeoutExpired) as error:
        return Verdict(False, "PDF", [f"the PDF tools could not be run ({type(error).__name__})"])
    if javascript.returncode != 0 or embedded.returncode != 0:
        verdict.passed = False
        verdict.reasons.append("the PDF tools could not read the file")
        return verdict
    if javascript.stdout.strip():
        verdict.passed = False
        verdict.reasons.append("holds JavaScript (pdfinfo -js printed text)")
    match = re.search(rb"(\d+) embedded files?", embedded.stdout)
    if match is None or int(match.group(1)) > 0:
        verdict.passed = False
        verdict.reasons.append("holds embedded files, or their number could not be read")
    data = path.read_bytes()
    for name, count in count_pdf_names(data, PDF_FAILING_NAMES).items():
        if count:
            verdict.passed = False
            verdict.reasons.append(f"the name {name.decode()} stands {count} time(s) in the file or in an unpacked stream")
    for name, count in count_pdf_names(data, PDF_NOTED_NAMES).items():
        if count:
            verdict.notes.append(f"the name {name.decode()} stands {count} time(s); not a failure by itself")
    return verdict


def screen_zip(path: Path, max_unpacked_bytes: int) -> Verdict:
    try:
        archive = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError):
        return Verdict(False, "ZIP archive", ["the archive could not be read"])
    with archive:
        members = archive.infolist()
        if len(members) > MAX_ARCHIVE_MEMBERS:
            return Verdict(False, "ZIP archive", [f"more than {MAX_ARCHIVE_MEMBERS} members"])
        names = [member.filename for member in members]
        lowered = [name.lower() for name in names]
        is_office = "[content_types].xml" in lowered
        verdict = Verdict(True, "Office file of the zipped kind" if is_office else "ZIP archive")
        total = sum(member.file_size for member in members)
        packed = sum(member.compress_size for member in members)
        verdict.notes.append(f"{len(members)} members, {total} bytes unpacked")
        if total > max_unpacked_bytes:
            verdict.passed = False
            verdict.reasons.append(f"unpacked size {total} bytes is above the limit of {max_unpacked_bytes}")
        if packed and total / packed > MAX_COMPRESSION_RATIO and total > 100 * 1024**2:
            verdict.passed = False
            verdict.reasons.append("the compression ratio is above the limit")
        for member, name in zip(members, lowered):
            if name.startswith("/") or name.startswith("\\") or ".." in Path(name).parts or re.match(r"^[a-z]:", name):
                verdict.passed = False
                verdict.reasons.append(f"a member's path leaves the folder: {member.filename[:80]}")
            if member.flag_bits & 0x1:
                verdict.passed = False
                verdict.reasons.append(f"an encrypted member: {member.filename[:80]}")
            if stat.S_ISLNK(member.external_attr >> 16):
                verdict.passed = False
                verdict.reasons.append(f"a member is a link: {member.filename[:80]}")
            if is_office and any(mark in "/" + name for mark in MACRO_MEMBER_MARKS):
                verdict.passed = False
                verdict.reasons.append(f"a macro part or embedded object: {member.filename[:80]}")
            if not is_office and name.endswith(REFUSED_NAME_ENDINGS):
                verdict.passed = False
                verdict.reasons.append(f"a member with a refused name ending: {member.filename[:80]}")
        if is_office:
            try:
                content_types = archive.read("[Content_Types].xml")[:MAX_TEXT_SAMPLE_BYTES * 16].lower()
            except KeyError:
                content_types = b""
            if b"macroenabled" in content_types or b"vbaproject" in content_types:
                verdict.passed = False
                verdict.reasons.append("its list of content types names macros")
        else:
            verdict.notes.append("members are screened one by one when the archive is unpacked")
    return verdict


def screen_file(path: Path, max_unpacked_bytes: int = 2 * 1024**3) -> Verdict:
    """Screen one file by the type found in its content. Reads the file; changes nothing."""
    name = path.name.lower()
    if name.endswith(REFUSED_NAME_ENDINGS):
        return Verdict(False, "refused by its name ending", [f"the name ends in a refused ending ({Path(name).suffix})"])
    with open(path, "rb") as handle:
        head = handle.read(MAX_TEXT_SAMPLE_BYTES)
    if not head:
        return Verdict(False, "empty file", ["the file is empty"])
    stripped = head.lstrip(b"\xef\xbb\xbf \t\r\n")
    if head.startswith(b"\x7fELF"):
        return Verdict(False, "program (ELF)", ["a program"])
    if head.startswith(b"MZ"):
        return Verdict(False, "program (Windows)", ["a program"])
    if head[:4] in (b"\xfe\xed\xfa\xce", b"\xfe\xed\xfa\xcf", b"\xce\xfa\xed\xfe", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe"):
        return Verdict(False, "program (Mach-O or Java class)", ["a program"])
    if head.startswith(b"#!"):
        return Verdict(False, "script", ["begins with #!, the mark of a script"])
    if head.startswith(b"%!PS"):
        return Verdict(False, "PostScript", ["PostScript is a programming language"])
    if head.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
        return Verdict(False, "old-format Office file or installer", ["this container can hold macros and cannot be cleared with certainty"])
    if head.startswith(b"%PDF-"):
        return screen_pdf(path)
    if head.startswith(b"PK\x03\x04") or head.startswith(b"PK\x05\x06"):
        return screen_zip(path, max_unpacked_bytes)
    if head.startswith(b"\x1f\x8b"):
        return Verdict(True, "GZIP file", notes=["its content is screened when it is unpacked"])
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return Verdict(True, "PNG picture")
    if head.startswith(b"\xff\xd8\xff"):
        return Verdict(True, "JPEG picture")
    if head.startswith((b"GIF87a", b"GIF89a")):
        return Verdict(True, "GIF picture")
    lowered = stripped[:2048].lower()
    if lowered.startswith((b"<!doctype html", b"<html")) or b"<script" in head.lower():
        return Verdict(False, "web page", ["a web page can hold scripts; web pages are kept as extracted text only"])
    control_byte_at = first_control_byte(path)
    if control_byte_at is not None:
        return Verdict(False, "unknown kind", [f"byte {control_byte_at} is a control byte, so this is not plain text; unknown kinds are not accepted"])
    if lowered.startswith(b"<?xml") or lowered.startswith(b"<"):
        if b"<!entity" in head.lower():
            return Verdict(False, "XML text", ["declares entities, which can make a reader open other files"])
        return Verdict(True, "XML text")
    return Verdict(True, "plain text")


def manifest_header() -> str:
    return (
        "# Download manifest\n\n"
        "Variant \"Evaluation of AI-designed Investment Models\". One row per file that the download gate accepted, written by "
        "`General tools/download_gate.py` when the file arrived. Files are kept exactly as downloaded and are never changed. "
        "A file that failed screening is not listed here: it stays in `_incoming` and the gate printed why.\n\n"
        "| # | Folder and file | Bytes | Source | Address | Type found | Screening | Terms | Who | When (local) | SHA-256 |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|\n"
    )


def count_manifest_rows(text: str) -> int:
    return len(re.findall(r"^\| \d+ \|", text, flags=re.MULTILINE))


def accept_file(waiting: Path, source: str, address: str, verdict: Verdict, terms: str, who: str, final_name: str) -> tuple[bool, str]:
    """Move a screened file into its source's folder and record it. Never overwrites. Returns (done, message)."""
    target_folder = DOWNLOADS / safe_file_name(source)
    target = target_folder / final_name
    if target.exists():
        return False, f"a file of this name is already accepted and is never overwritten: {target.relative_to(DOWNLOADS)}"
    target_folder.mkdir(parents=True, exist_ok=True)
    digest = sha256_file(waiting)
    size = waiting.stat().st_size
    shutil.move(str(waiting), str(target))
    os.chmod(target, 0o444)
    if not MANIFEST.exists():
        MANIFEST.write_text(manifest_header(), encoding="utf-8")
    number = count_manifest_rows(MANIFEST.read_text(encoding="utf-8")) + 1
    relative = str(target.relative_to(DOWNLOADS))
    cells = [str(number), f"`{relative}`", f"{size:,}", source, address, verdict.kind, "passed" + (" (" + "; ".join(verdict.notes) + ")" if verdict.notes else ""), terms, who, dt.datetime.now().strftime("%Y-%m-%d %H:%M"), f"`{digest}`"]
    row = "| " + " | ".join(cell.replace("|", "/").replace("\n", " ") for cell in cells) + " |\n"
    with open(MANIFEST, "a", encoding="utf-8") as handle:
        handle.write(row)
    with open(HASH_LIST, "a", encoding="utf-8") as handle:
        handle.write(f"{digest}  {relative}\n")
    return True, f"accepted | {relative} | {size} bytes | sha256 {digest[:16]}"


class TrustedRedirects(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only to a trusted host."""

    def redirect_request(self, request, file_pointer, code, message, headers, new_url):
        host = urllib.parse.urlsplit(new_url).hostname or ""
        if not host_is_trusted(host):
            raise urllib.error.URLError(f"redirect to a host that is not on the list: {host}")
        closed = price_provider_refusal(new_url)   # rule 7
        if closed:
            raise urllib.error.URLError(f"redirect to a price provider ({host}) while the price collection is {closed}")
        return super().redirect_request(request, file_pointer, code, message, headers, new_url)


def read_auth_header(path: Path) -> tuple[str, str]:
    """Read one line 'Name: value' from a file of at most 4096 bytes. Returns (name, value)."""
    with open(path, "rb") as handle:
        raw = handle.read(4097)
    if len(raw) > 4096:
        raise ValueError("the header file is longer than 4096 bytes")
    line = raw.decode("ascii").strip()
    name, separator, value = line.partition(":")
    if not separator or not name.strip() or not value.strip() or "\n" in line or "\r" in line:
        raise ValueError("the header file must hold exactly one line of the form 'Name: value'")
    return name.strip(), value.strip()


KEY_PLACEHOLDER = "KEY_FROM_FILE"

try:
    import fcntl
except ImportError:  # not a POSIX system: the gate then runs without the lock, and the rule "one fetching job at a time" has to be kept by the callers
    fcntl = None
LOCK_NAME = "fetch lock (one fetch of the gate at a time)"
SECONDS_BETWEEN_STARTS = 1.1


def take_fetch_lock(folder: Path = INCOMING, gap: float = SECONDS_BETWEEN_STARTS):
    """Wait until no other fetch of the gate runs and until `gap` seconds have passed since the last fetch started. Returns the open lock file; the lock is held until that file is closed or the process ends.

    Added 2026-11-27 (decision record, entries 398 to 400): several programs call the gate in the same hour (share prices, economy series). The waiting folder is named by the second and the manifest
    gets a numbered row per file, so two fetches at the same moment could collide. With the lock a second caller waits its turn instead."""
    folder.mkdir(parents=True, exist_ok=True)
    handle = open(folder / LOCK_NAME, "a")
    if fcntl is None:
        return handle
    fcntl.flock(handle, fcntl.LOCK_EX)
    wait = gap - (time.time() - os.path.getmtime(handle.name))
    if 0 < wait <= gap:
        time.sleep(wait)
    os.utime(handle.name)
    return handle


def address_with_key(address: str, key: str) -> str:
    """Return the address with the placeholder KEY_FROM_FILE replaced by the key, percent-encoded.

    For a source that takes its key only inside the address, and only where the student has permitted that
    (decision record, entry 64: Alpha Vantage). The address with the placeholder is what is printed and written
    to the manifest; the address with the key is used for the request alone."""
    if address.count(KEY_PLACEHOLDER) != 1:
        raise ValueError("the address must hold the placeholder KEY_FROM_FILE exactly once")
    if not key or any(character.isspace() for character in key):
        raise ValueError("the key file must hold one word")
    return address.replace(KEY_PLACEHOLDER, urllib.parse.quote(key, safe=""))


def read_key_file(path: Path) -> str:
    """Read one word from a file of at most 4096 bytes."""
    with open(path, "rb") as handle:
        raw = handle.read(4097)
    if len(raw) > 4096:
        raise ValueError("the key file is longer than 4096 bytes")
    return raw.decode("ascii").strip()


def command_fetch(arguments: argparse.Namespace) -> int:
    parts = urllib.parse.urlsplit(arguments.url)
    host = parts.hostname or ""
    if parts.scheme not in ("https", "http"):
        print(f"refused | not an http(s) address | {arguments.url}")
        return 2
    if not host_is_trusted(host):
        print(f"refused | host is not on the list of trusted hosts | {host}")
        return 2
    closed = price_provider_refusal(arguments.url)   # rule 7, before any request (the size request included) and before a key file is read
    if closed:
        print(f"refused | the address asks the price provider {host} for price information, and the price collection is {closed} | it is opened only in that file (`Data collection pipeline.md`, section 19.9) | no request was sent")
        return 2
    heavy_bound, heavy_text = heavy_collection_bound()   # rule 8
    limit = arguments.max_bytes
    if heavy_bound is not None and heavy_bound < limit:
        limit = heavy_bound
        print(f"heavy collection | {heavy_text} | the byte limit of this fetch is lowered to {limit}")
    user_agent = USER_AGENT
    if host_asks_for_contact(host):
        if not arguments.contact:
            print(f"refused | {host} asks automated clients to name a contact; pass --contact with a text the student has given")
            return 2
        user_agent = arguments.contact
    name = safe_file_name(arguments.name or Path(urllib.parse.unquote(parts.path)).name or "download")
    opener = urllib.request.build_opener(TrustedRedirects())
    headers = {"User-Agent": user_agent, "Accept-Encoding": "identity"}
    if arguments.auth_header_file:
        # A key of the student is sent as a request header, never as part of the address, so that it reaches
        # neither the manifest nor a server log of addresses. Its value is never printed.
        header_name, header_value = read_auth_header(Path(arguments.auth_header_file))
        headers[header_name] = header_value
        print(f"key | sent as the header {header_name} from the file {Path(arguments.auth_header_file).name}")
    request_address = arguments.url
    if arguments.key_in_address_file:
        request_address = address_with_key(arguments.url, read_key_file(Path(arguments.key_in_address_file)))
        print(f"key | put into the address of the request in place of {KEY_PLACEHOLDER}, from the file {Path(arguments.key_in_address_file).name}; the manifest keeps the placeholder")
    lock = take_fetch_lock()  # held until this process ends: one fetch of the gate at a time, whoever calls it
    stated_size = None
    if arguments.skip_size_request:
        # Some sources count every request against a small allowance (Alpha Vantage: one a second, 25 a day).
        print("note | the size was not asked for before the download (--skip-size-request); the byte limit applies")
    else:
        try:
            with opener.open(urllib.request.Request(request_address, headers=headers, method="HEAD"), timeout=NETWORK_TIMEOUT_SECONDS) as response:
                if response.headers.get("Content-Length", "").isdigit():
                    stated_size = int(response.headers["Content-Length"])
        except (urllib.error.URLError, OSError) as error:
            print(f"note | the size could not be read before the download ({type(error).__name__}); the byte limit applies")
    print(f"size stated by the server | {stated_size if stated_size is not None else 'not stated'} | byte limit {limit}")
    if stated_size is not None and stated_size > limit:
        if limit < arguments.max_bytes:
            print(f"refused | the file is larger than {limit} bytes, and heavy collection is closed | it is opened only in `{collection_switch().HEAVY_SETTINGS_FILE}` (`Data collection pipeline.md`, section 19.10)")
        else:
            print("refused | the file is larger than the byte limit; pass a larger --max-bytes if the student's disk rule allows it")
        return 2
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    fits, left = room_decision(shutil.disk_usage(DOWNLOADS).free, (stated_size or limit) * arguments.room_factor)
    print(f"room on the disk | free after download and copies (factor {arguments.room_factor}) {left} bytes | reserve {RESERVE_FREE_BYTES} | {'fits' if fits else 'DOES NOT FIT'}")
    if not fits:
        print("refused | the reserve of free room would be touched; tell the student how much room is needed")
        return 2
    waiting_folder = INCOMING / f"{dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')} {safe_file_name(arguments.source)}"
    waiting_folder.mkdir(parents=True, exist_ok=False)
    waiting = waiting_folder / name
    received = 0
    try:
        with opener.open(urllib.request.Request(request_address, headers=headers), timeout=NETWORK_TIMEOUT_SECONDS) as response, open(waiting, "xb") as handle:
            while True:
                block = response.read(CHUNK_BYTES)
                if not block:
                    break
                received += len(block)
                if received > limit:
                    print(f"stopped | more than {limit} bytes arrived{' (heavy collection is closed)' if limit < arguments.max_bytes else ''}; the partial file stays in the waiting folder")
                    return 2
                handle.write(block)
    except (urllib.error.URLError, OSError) as error:
        print(f"failed | the download did not complete | {type(error).__name__}: {str(error)[:200]}")
        return 2
    print(f"received | {received} bytes | {waiting.relative_to(DOWNLOADS)}")
    # An archive that is known to be large and is read as a stream, never unpacked, may get a higher limit from the person who runs the command.
    verdict = screen_file(waiting, arguments.max_unpacked_bytes) if arguments.max_unpacked_bytes else screen_file(waiting)
    print(f"screening | {verdict.line()}")
    if not verdict.passed:
        print(f"left waiting | {waiting.relative_to(DOWNLOADS)} | not opened, not deleted; tell the student")
        return 1
    done, message = accept_file(waiting, arguments.source, arguments.url, verdict, arguments.terms, arguments.who, name)
    print(message if done else f"left waiting | {message}")
    return 0 if done else 1


def command_screen(arguments: argparse.Namespace) -> int:
    worst = 0
    for text in arguments.files:
        path = Path(text)
        if not path.is_file():
            print(f"no such file | {text}")
            worst = 2
            continue
        verdict = screen_file(path)
        print(f"{path.name} | {path.stat().st_size} bytes | {verdict.line()}")
        worst = max(worst, 0 if verdict.passed else 1)
    return worst


def command_unpack(arguments: argparse.Namespace) -> int:
    archive_path = Path(arguments.archive).resolve()
    if DOWNLOADS.resolve() not in archive_path.parents:
        print("refused | only an accepted file under Data downloads is unpacked")
        return 2
    target = archive_path.parent / (archive_path.name + " (unpacked)")
    if target.exists():
        print(f"refused | the folder exists already and is never overwritten | {target.relative_to(DOWNLOADS)}")
        return 2
    verdict = screen_file(archive_path)
    if not verdict.passed or verdict.kind not in ("ZIP archive", "GZIP file"):
        print(f"refused | {verdict.line()}")
        return 2
    free = shutil.disk_usage(DOWNLOADS).free
    waiting = INCOMING / f"{dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')} unpacking {safe_file_name(archive_path.name)}"
    waiting.mkdir(parents=True, exist_ok=False)
    written: list[Path] = []
    if verdict.kind == "GZIP file":
        inner = waiting / safe_file_name(archive_path.name[:-3] if archive_path.name.lower().endswith(".gz") else archive_path.name + ".out")
        total = 0
        with gzip.open(archive_path, "rb") as source, open(inner, "xb") as handle:
            while True:
                block = source.read(CHUNK_BYTES)
                if not block:
                    break
                total += len(block)
                if not room_decision(free, total)[0]:
                    print("stopped | unpacking would touch the reserve of free room; the partial file stays in the waiting folder")
                    return 2
                handle.write(block)
        written.append(inner)
    else:
        with zipfile.ZipFile(archive_path) as archive:
            members = [member for member in archive.infolist() if not member.is_dir()]
            if not room_decision(free, sum(member.file_size for member in members))[0]:
                print("refused | unpacking would touch the reserve of free room")
                return 2
            for member in members:
                inner = waiting / Path(*[safe_file_name(part) for part in Path(member.filename).parts])
                inner.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, open(inner, "xb") as handle:
                    shutil.copyfileobj(source, handle, CHUNK_BYTES)
                written.append(inner)
    failed = 0
    for inner in written:
        member_verdict = screen_file(inner)
        print(f"member | {inner.relative_to(waiting)} | {inner.stat().st_size} bytes | {member_verdict.line()}")
        failed += 0 if member_verdict.passed else 1
    if failed:
        print(f"left waiting | {failed} member(s) failed; the unpacked folder stays in _incoming, not opened further, not deleted | {waiting.relative_to(DOWNLOADS)}")
        return 1
    shutil.move(str(waiting), str(target))
    for inner in target.rglob("*"):
        if inner.is_file():
            os.chmod(inner, 0o444)
    print(f"unpacked | {len(written)} member(s) | {target.relative_to(DOWNLOADS)}")
    return 0


DELETED_LIST = DOWNLOADS / "Deleted files.tsv"
DELETED_COLUMNS = ["folder_and_file", "bytes", "sha256", "deleted_local_time", "reason"]


def deleted_files() -> set[str]:
    """The files that were deleted on record (first column of "Deleted files.tsv"); empty if there is no such list."""
    if not DELETED_LIST.exists():
        return set()
    with open(DELETED_LIST, newline="", encoding="utf-8") as handle:
        return {row["folder_and_file"] for row in csv.DictReader(handle, delimiter="\t")}


def command_retire(arguments: argparse.Namespace) -> int:
    """Delete accepted downloads that are no longer needed, and write each into "Deleted files.tsv".

    The manifest row of a deleted file stays, so its address is kept and the file can be fetched again. Nothing is
    deleted unless the person running the command passes --yes-delete."""
    if not arguments.yes_delete:
        print("refused | nothing is deleted without --yes-delete, given by the person who runs the command")
        return 2
    if not arguments.reason.strip():
        print("refused | a reason is needed")
        return 2
    recorded: dict[str, str] = {}
    with open(HASH_LIST, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                digest, relative = line.rstrip("\n").split("  ", 1)
                recorded[relative] = digest
    is_new = not DELETED_LIST.exists()
    done = 0
    with open(DELETED_LIST, "a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        if is_new:
            writer.writerow(DELETED_COLUMNS)
        for relative in arguments.files:
            path = DOWNLOADS / relative
            if relative not in recorded:
                print(f"skipped | not an accepted download | {relative}")
                continue
            if not path.is_file():
                print(f"skipped | not on disk | {relative}")
                continue
            size = path.stat().st_size
            os.chmod(path, 0o644)
            path.unlink()
            writer.writerow([relative, size, recorded[relative], dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), arguments.reason])
            done += 1
            print(f"deleted | {relative} | {size} bytes")
    print(f"deleted on record | {done}")
    return 0


def command_verify(arguments: argparse.Namespace) -> int:
    if not HASH_LIST.exists():
        print("no list of hashes yet | nothing to verify")
        return 0
    differing = missing = same = on_record = 0
    gone = deleted_files()
    with open(HASH_LIST, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            digest, relative = line.rstrip("\n").split("  ", 1)
            path = DOWNLOADS / relative
            if not path.is_file() and relative in gone:
                on_record += 1
            elif not path.is_file():
                missing += 1
                print(f"WARNING | listed file is not on disk | {relative}")
            elif sha256_file(path) != digest:
                differing += 1
                print(f"WARNING | the file differs from its recorded hash | {relative}")
            else:
                same += 1
    print(f"verified | same {same} | differing {differing} | missing {missing} | deleted on record {on_record}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="The download gate of the variant: screen, fetch, unpack, verify.")
    commands = parser.add_subparsers(dest="command", required=True)
    screen = commands.add_parser("screen", help="print the verdict for files already on disk")
    screen.add_argument("files", nargs="+")
    screen.set_defaults(run=command_screen)
    fetch = commands.add_parser("fetch", help="fetch one file, screen it, accept it or leave it waiting")
    fetch.add_argument("--url", required=True)
    fetch.add_argument("--source", required=True, help="name of the source; becomes the folder name")
    fetch.add_argument("--name", default="", help="file name to store under; default: the last part of the address")
    fetch.add_argument("--terms", default="not read", help="what was read about terms or licence")
    fetch.add_argument("--who", default="AI (Claude)")
    fetch.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    fetch.add_argument("--room-factor", type=int, default=3, help="the download's size is counted this many times against the disk (file, unpacked data, copies)")
    fetch.add_argument("--max-unpacked-bytes", type=int, default=0, help="for one large archive that will be read as a stream and never unpacked: the highest unpacked size that still passes screening; default: the gate's limit of 2 GiB; only the person running the command decides this")
    fetch.add_argument("--contact", default="", help="contact text for hosts that ask automated clients for one; given by the student")
    fetch.add_argument("--auth-header-file", default="", help="file with one line 'Name: value' that is sent as a request header; for a key that the student created; the value is never printed or stored")
    fetch.add_argument("--key-in-address-file", default="", help="file with one word that replaces KEY_FROM_FILE in the address for the request only; for a source that takes its key only in the address, and only where the student permitted it; the manifest and the output keep the placeholder")
    fetch.add_argument("--skip-size-request", action="store_true", help="do not ask the server for the size first; for sources that count every request; the byte limit still applies")
    fetch.set_defaults(run=command_fetch)
    unpack = commands.add_parser("unpack", help="unpack an accepted ZIP or GZIP file beside itself, screening every member")
    unpack.add_argument("--archive", required=True)
    unpack.set_defaults(run=command_unpack)
    verify = commands.add_parser("verify", help="hash every accepted file again; warns, stops nothing")
    verify.set_defaults(run=command_verify)
    retire = commands.add_parser("retire", help="delete accepted downloads that are no longer needed and write them into the list of deleted files; the manifest rows stay")
    retire.add_argument("files", nargs="+", help="paths relative to the downloads folder")
    retire.add_argument("--reason", required=True)
    retire.add_argument("--yes-delete", action="store_true", help="without this flag nothing is deleted; only the person running the command decides this")
    retire.set_defaults(run=command_retire)
    arguments = parser.parse_args()
    return arguments.run(arguments)


if __name__ == "__main__":
    sys.exit(main())
