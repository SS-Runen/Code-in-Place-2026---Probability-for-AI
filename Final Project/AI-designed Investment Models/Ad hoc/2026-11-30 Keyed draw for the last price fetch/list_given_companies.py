#!/usr/bin/env python3
"""Writes the list of the companies that were given when the queue of the keyed draw was built at 13:40 on 2026-11-30: the covered companies with prices on disk then.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (decision record, entry 436), so that the draw's starting set stands in a file that is in git; the folder of processed data is not.
A company was given then if the price tool counts it as having prices on disk now and the queue of the draw does not list it with a place (the queue lists every company that was still to fetch when it was built).
It reads the price tool's view of the files on disk and the copy of the queue beside it, and writes one table into its own folder; it refuses to replace the table unless --overwrite is given. Output: labels and data only.
"""
import csv
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
QUEUE_COPY = HERE / "queue of the keyed draw as written at 13.40 on 2026-11-30 (copy; the folder of processed data is not in git).tsv"
OUT = HERE / "companies given when the queue of the keyed draw was built (prices on disk at 13.40 on 2026-11-30).tsv"

spec = importlib.util.spec_from_file_location("price_draw_for_the_list", VARIANT / "General tools" / "price_draw.py")
draw = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = draw
spec.loader.exec_module(draw)
tool = draw.price_tool()
given_now, _frame, _without_a_year, _everyone = draw.frame_and_given(tool)
with open(QUEUE_COPY, encoding="utf-8", newline="") as handle:
    listed = {row["company_number"] for row in csv.DictReader(handle, delimiter="\t")}
given = sorted((unit for unit in given_now if unit["id"] not in listed), key=lambda unit: int(unit["id"]))
if OUT.exists() and "--overwrite" not in sys.argv:
    raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {OUT.name}")
with open(OUT, "w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
    writer.writerow(["company_number", "side", *tool.FEATURES, "fiscal_years_with_profit_and_a_listed_price", "symbols_with_prices_on_disk"])
    for unit in given:
        writer.writerow([unit["id"], unit["side"], *[unit[feature] for feature in tool.FEATURES], unit["periods"], ", ".join(unit["held"])])
print(f"table | {OUT.name} | rows {len(given)} | training side {sum(1 for unit in given if unit['side'] == 'training')} | test side {sum(1 for unit in given if unit['side'] == 'test')} | outside the United States {sum(1 for unit in given if unit['home_economy'] != 'US')} | home economies {len({unit['home_economy'] for unit in given})}")
