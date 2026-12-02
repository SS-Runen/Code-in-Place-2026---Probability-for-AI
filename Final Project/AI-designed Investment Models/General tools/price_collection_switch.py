#!/usr/bin/env python3
"""The switch of the price collection: the rules by which `Price collection settings.tsv` (in the variant folder) is read, in one place, so that
`General tools/run_pipeline.py` (its fetch step prices) and `General tools/price_collection.py` (its commands collect and fetch --run) read it alike.

Written by the AI (Claude Opus 5.5) on 2026-12-02. The functions were written inside `General tools/run_pipeline.py` at the student's order of 15:40:25 (decision record,
entries 522 and 523) and moved here without a change of what they do at the student's answer of 16:08:13, "Yes, add the guard" (entry 525), so that the price tool reads
the switch too. This module reads one small file and writes nothing; it has no command of its own and imports only the standard library, so that it loads on any system.

Added at the student's answer of 16:17:19, "Yes, guard the gate" (entry 527): PRICE_PROVIDER_HOSTS and is_price_provider_host, by which `General tools/download_gate.py`
tells a request to a price provider from other requests; it refused every such request while the collection was closed.

Changed at the student's message of 16:27:58 (entry 529, "No. Only block price information collection and other heavy data collection tasks."): the gate now refuses only
requests for price information (is_price_information_request); the providers' lists of symbols (is_price_list_request) pass. Added at the student's answers of entry 530:
the switch of heavy collection, `Heavy collection settings.tsv` (read_heavy_settings, heavy_settings, heavy_byte_bound, heavy_state_text). While it does not say open, the gate
takes no file larger than its row "largest file while closed" (100,000,000 bytes as written), from any host; an absent or invalid file keeps that bound (HEAVY_DEFAULT_BOUND).

The file is a table with the columns setting, value, allowed values, what the value does and set by; this module reads setting, value and, for the row state, set by.
The collection is open only when the file is read without a problem and says state open. Every problem keeps it closed (an absent file, a file without the columns setting
and value, a missing or doubled setting, a state other than open or closed, open with an empty column set by, a queue that is not a table inside the variant folder,
a rule of the second provider other than yes or no, a provider other than those of KEY_FILES).
"""
from __future__ import annotations

import urllib.parse
from pathlib import Path

SETTINGS_FILE = "Price collection settings.tsv"
MAX_BYTES = 100_000
KEY_FILES = {"Tiingo": "Keys (never commit)/tiingo auth header.txt", "Alpha Vantage": "Keys (never commit)/alpha vantage key.txt"}
SETTING_NAMES = ("state", "queue", "second provider takes next", "providers")
PRICE_PROVIDER_HOSTS = ("tiingo.com", "alphavantage.co")   # the hosts of the two price providers; a host counts if it equals one or ends with "." + one (entry 527)
# The providers' lists of symbols, which are not price information (entry 529): Tiingo's list of supported symbols, and Alpha Vantage's lists of listed or delisted stocks.
TIINGO_LIST_PATHS = ("/docs/tiingo/daily/supported_tickers.zip",)
ALPHA_VANTAGE_LIST_FUNCTIONS = ("LISTING_STATUS",)

# The switch of heavy collection (added 2026-12-02 at the student's answers of entry 530): while `Heavy collection settings.tsv` does not say state open,
# `General tools/download_gate.py` takes no file larger than the row "largest file while closed" (in bytes) from any host.
HEAVY_SETTINGS_FILE = "Heavy collection settings.tsv"
HEAVY_SETTING_NAMES = ("state", "largest file while closed")
HEAVY_DEFAULT_BOUND = 100_000_000   # bytes; the student's bound of entry 530 (100 MB, decimal); used also when the file is absent or invalid


def is_price_provider_host(host: str | None) -> bool:
    """True if the host is that of a price provider or a subdomain of one; 'tiingo.com.example.org' and 'nottiingo.com' are not. Pure."""
    host = (host or "").lower().rstrip(".")
    return any(host == name or host.endswith("." + name) for name in PRICE_PROVIDER_HOSTS)


def is_price_list_request(address: str) -> bool:
    """True if the address asks a price provider for one of its lists of symbols (TIINGO_LIST_PATHS, ALPHA_VANTAGE_LIST_FUNCTIONS), which carry no prices. Pure."""
    parts = urllib.parse.urlsplit(address)
    host = (parts.hostname or "").lower().rstrip(".")
    if host == "tiingo.com" or host.endswith(".tiingo.com"):
        return parts.path in TIINGO_LIST_PATHS
    if host == "alphavantage.co" or host.endswith(".alphavantage.co"):
        functions = urllib.parse.parse_qs(parts.query).get("function", [])
        return len(functions) == 1 and functions[0].upper() in ALPHA_VANTAGE_LIST_FUNCTIONS
    return False


def is_price_information_request(address: str) -> bool:
    """True if the address is at a price provider and is not one of its lists of symbols (entry 529). Every other request to a provider counts as price
    information, also one of a kind not named here, so that an unknown kind stays blocked while the collection is closed. Pure."""
    return is_price_provider_host(urllib.parse.urlsplit(address).hostname) and not is_price_list_request(address)


def read_heavy_settings(text: str | None) -> tuple[dict[str, str], list[str]]:
    """The settings of heavy collection from the text of `Heavy collection settings.tsv` (None: the file is absent), and the problems found. Pure.
    Every problem keeps heavy collection closed, with the bound HEAVY_DEFAULT_BOUND."""
    if text is None:
        return {}, [f"is absent (it belongs in the variant folder and in git)"]
    lines = [line.rstrip("\r") for line in text.lstrip("﻿").split("\n") if line.strip()]
    header = lines[0].split("\t") if lines else []
    if "setting" not in header or "value" not in header:
        return {}, ["has no heading with the columns setting and value"]
    settings, problems = {}, []
    for line in lines[1:]:
        cells = dict(zip(header, [cell.strip() for cell in line.split("\t")]))
        name = cells.get("setting", "")
        if name in settings:
            problems.append(f"has two rows for the setting {name}")
        settings[name] = cells.get("value", "")
        if name == "state":
            settings["state set by"] = cells.get("set by", "")
    for name in HEAVY_SETTING_NAMES:
        if name not in settings:
            problems.append(f"has no row for the setting {name}")
    if settings.get("state", "open") not in ("open", "closed"):
        problems.append(f"says state '{settings['state']}', which is neither open nor closed")
    if settings.get("state") == "open" and not settings.get("state set by"):
        problems.append("says state open but its column set by is empty: write there who opened it and the entry of the decision record")
    bound = settings.get("largest file while closed", "1")
    if not bound.isdigit() or int(bound) < 1:
        problems.append(f"says largest file while closed '{bound}', which is not a whole number of bytes of at least 1")
    return settings, problems


def heavy_settings(root: Path) -> tuple[dict[str, str], list[str]]:
    """Reads `Heavy collection settings.tsv` of the folder root (at most MAX_BYTES) and returns read_heavy_settings of its text."""
    path = root / HEAVY_SETTINGS_FILE
    if not path.is_file():
        return read_heavy_settings(None)
    if path.stat().st_size > MAX_BYTES:
        return {}, [f"is larger than {MAX_BYTES} bytes, which no table of two settings needs"]
    return read_heavy_settings(path.read_text(encoding="utf-8", errors="replace"))


def heavy_byte_bound(settings: dict[str, str], problems: list[str]) -> int | None:
    """None while heavy collection is open (read without a problem, state open); otherwise the largest file in bytes that the gate takes:
    the file's row when it was read without a problem, HEAVY_DEFAULT_BOUND when it has a problem. Pure."""
    if problems:
        return HEAVY_DEFAULT_BOUND
    return None if settings.get("state") == "open" else int(settings["largest file while closed"])


def heavy_state_text(settings: dict[str, str], problems: list[str]) -> str:
    """One line on the state of heavy collection. Pure."""
    if problems:
        return f"closed with the bound {HEAVY_DEFAULT_BOUND} bytes: `{HEAVY_SETTINGS_FILE}` " + "; ".join(problems)
    if settings["state"] == "open":
        return f"open (set by: {settings.get('state set by') or 'not said'}; `{HEAVY_SETTINGS_FILE}`)"
    return f"closed, files up to {int(settings['largest file while closed'])} bytes (set by: {settings.get('state set by') or 'not said'}; `{HEAVY_SETTINGS_FILE}`)"


def read_price_settings(text: str | None) -> tuple[dict[str, str], list[str]]:
    """The settings of the price collection from the text of `Price collection settings.tsv` (None: the file is absent), and the problems found. Pure.
    The file is a table with the columns setting, value and set by (other columns are for the reader). Every problem keeps the collection closed."""
    if text is None:
        return {}, ["is absent (it belongs in the variant folder and in git)"]
    lines = [line.rstrip("\r") for line in text.lstrip("﻿").split("\n") if line.strip()]
    header = lines[0].split("\t") if lines else []
    if "setting" not in header or "value" not in header:
        return {}, ["has no heading with the columns setting and value"]
    settings, problems = {}, []
    for line in lines[1:]:
        cells = dict(zip(header, [cell.strip() for cell in line.split("\t")]))
        name = cells.get("setting", "")
        if name in settings:
            problems.append(f"has two rows for the setting {name}")
        settings[name] = cells.get("value", "")
        if name == "state":
            settings["state set by"] = cells.get("set by", "")
    for name in SETTING_NAMES:
        if name not in settings:
            problems.append(f"has no row for the setting {name}")
    if settings.get("state", "open") not in ("open", "closed"):
        problems.append(f"says state '{settings['state']}', which is neither open nor closed")
    if settings.get("state") == "open" and not settings.get("state set by"):
        problems.append("says state open but its column set by is empty: write there who opened it and the entry of the decision record")
    queue = settings.get("queue", "x.tsv")
    if not queue or queue.startswith("/") or ".." in Path(queue).parts or not queue.endswith(".tsv"):
        problems.append(f"names the queue '{queue}', which is not a table (.tsv) inside the variant folder, given relative to it")
    if settings.get("second provider takes next", "yes") not in ("yes", "no"):
        problems.append(f"says second provider takes next '{settings['second provider takes next']}', which is neither yes nor no")
    providers = [name.strip() for name in settings.get("providers", "Tiingo").split(",")]
    if not providers or any(name not in KEY_FILES for name in providers) or len(set(providers)) != len(providers):
        problems.append(f"names the providers '{settings.get('providers', '')}'; allowed: " + ", ".join(KEY_FILES) + ", each once, separated by a comma")
    return settings, problems


def price_settings(root: Path) -> tuple[dict[str, str], list[str]]:
    """Reads `Price collection settings.tsv` of the folder root (at most MAX_BYTES) and returns read_price_settings of its text."""
    path = root / SETTINGS_FILE
    if not path.is_file():
        return read_price_settings(None)
    if path.stat().st_size > MAX_BYTES:
        return {}, [f"is larger than {MAX_BYTES} bytes, which no table of four settings needs"]
    return read_price_settings(path.read_text(encoding="utf-8", errors="replace"))


def price_collection_state(settings: dict[str, str], problems: list[str]) -> str:
    """'open' only when the file was read without a problem and says state open; 'closed' in every other case. Pure."""
    return "open" if not problems and settings.get("state") == "open" else "closed"


def price_state_text(settings: dict[str, str], problems: list[str]) -> str:
    """One line on the state of the price collection. Pure."""
    if problems:
        return f"closed: `{SETTINGS_FILE}` " + "; ".join(problems)
    return f"{settings['state']} (set by: {settings.get('state set by') or 'not said'}; `{SETTINGS_FILE}`)"
