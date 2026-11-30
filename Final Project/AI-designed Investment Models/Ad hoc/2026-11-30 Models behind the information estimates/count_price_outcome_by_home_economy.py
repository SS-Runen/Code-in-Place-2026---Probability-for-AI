#!/usr/bin/env python3
"""Counts the training-side covered companies that have the queue's price outcome O3 on disk now, and how many of them have the United States as their home economy.

Written by the AI (Claude Fable 5.2) on 2026-11-30 for `description (written by the AI, 2026-11-30).md` of this folder, section 4.6.
It loads `General tools/price_collection.py` by its path and uses that tool's own readers (covered_companies, files_on_disk, file_span, holds_the_company, price_outcome), so that the count follows the rule by which the tool itself decides whether a company has O3.
It reads tables and price files and writes nothing. Bounds: those of the tool's readers (a price file is at most MAX_PRICE_BYTES). Output: one labelled line.
"""
from __future__ import annotations

import importlib.util
import sys
from collections import Counter
from pathlib import Path

VARIANT = Path(__file__).resolve().parent.parent.parent


def main() -> int:
    spec = importlib.util.spec_from_file_location("price_collection_read_only", VARIANT / "General tools" / "price_collection.py")
    tool = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = tool
    spec.loader.exec_module(tool)
    files = tool.files_on_disk()
    spans = {symbol: tool.file_span(path) for symbol, path in files.items()}
    with_price_outcome = []
    for company in tool.covered_companies():
        if company["side"] != "training":
            continue
        for symbol in company["at_provider"] + company.get("other_holder_at_provider", []):
            if symbol in files and tool.holds_the_company(spans.get(symbol), company.get("key_spans", {}).get(symbol, [("", "")])) and tool.price_outcome(files[symbol]) is not None:
                with_price_outcome.append(company)
                break
    economies = Counter(company["home_economy"] for company in with_price_outcome)
    print(f"training companies with the price outcome on disk now | {len(with_price_outcome)} | of them with the United States as home economy | {economies['US']} | outside the United States | {len(with_price_outcome) - economies['US']} | home economies | {len(economies)} | price files on disk | {len(files)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
