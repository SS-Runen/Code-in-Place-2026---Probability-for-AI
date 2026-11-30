#!/usr/bin/env python3
"""Checks the order of the keyed draw with nothing but files that are in git: the copy of the queue of the draw, the list of the companies given, the copy of the fetch log (all beside this script) and `Data splits/Split register.md`.

Written by the AI (Claude Fable 5.2) on 2026-11-30 (decision record, entry 436), for a reader who has the repository and not the downloaded or processed data.
It does not compute the chances anew: they need the table of measures and the price files, which are not in git (`check_note_numbers.py` beside this script does that on the computer that has them). It checks what follows from the chances:
  V1  every keyed fraction is the one that SHA-256 of "<seed text of the master split>|price draw of 2026-11-30|<company number>" gives;
  V2  every place is the keyed fraction divided by the chance (the queue states the chance with 6 decimals, so the place is compared within one part in a thousand);
  V3  the companies stand in the order of their places, and the companies without a place stand last, in the order of their keyed fractions;
  V4  every company stands once; no given company is in the queue;
  V5  the chances times the symbols sum to the 568 symbols planned;
  V6  the companies marked as the stretch planned are the longest stretch from the start whose different symbols fit into 568;
  V7  the requests that the fetch log holds since 13:40 on 2026-11-30 are the first symbols of the queue, in its order.
`--plant-error` uses another seed text, so V1 must fail. It reads four files and writes nothing. Output: one labelled line per check. Exit code 1 if a check fails.
"""
import csv
import hashlib
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
QUEUE = HERE / "queue of the keyed draw as written at 13.40 on 2026-11-30 (copy; the folder of processed data is not in git).tsv"
GIVEN = HERE / "companies given when the queue of the keyed draw was built (prices on disk at 13.40 on 2026-11-30).tsv"
DRAW_NAME = "price draw of 2026-11-30"
PLACE = "place_in_the_draw_keyed_fraction_divided_by_chance"
SYMBOLS = 568
START_OF_THE_DRAW = time.mktime((2026, 11, 30, 13, 40, 0, 0, 0, -1))


def table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def seed_text() -> str:
    for line in (VARIANT / "Data splits" / "Split register.md").read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 6 and cells[0] == "master":
            return cells[5] + (" (planted)" if "--plant-error" in sys.argv else "")
    raise SystemExit("refused | the split register holds no line of the split named master")


def keyed_fraction(seed: str, company: str) -> float:
    return int(hashlib.sha256(f"{seed}|{DRAW_NAME}|{company}".encode("utf-8")).hexdigest()[:13], 16) / 16 ** 13


def symbols_of(row: dict) -> list[str]:
    return [symbol.strip() for symbol in row["symbols_to_fetch"].split(",") if symbol.strip()]


queue, given, seed = table(QUEUE), table(GIVEN), seed_text()
placed = [row for row in queue if row[PLACE]]
last = [row for row in queue if not row[PLACE]]
results = []
results.append(("V1 keyed fractions that differ from the one computed from the seed text of the master split", 0, sum(1 for row in queue if abs(float(row["keyed_fraction"]) - keyed_fraction(seed, row["company_number"])) > 5.1e-10)))
results.append(("V2 places that differ from the keyed fraction divided by the chance by more than one part in a thousand", 0, sum(1 for row in placed if abs(float(row[PLACE]) - float(row["keyed_fraction"]) / float(row["chance_at_the_symbols_planned"])) > 1e-3 * float(row[PLACE]) + 1e-6)))
places = [float(row[PLACE]) for row in placed]
results.append(("V3 the companies with a place stand first and in the order of their places; those without stand last in the order of their keyed fractions", (True, True, True),
                (queue[:len(placed)] == placed, places == sorted(places), [float(row["keyed_fraction"]) for row in last] == sorted(float(row["keyed_fraction"]) for row in last))))
results.append(("V4 rows of the queue; with a place; without; companies standing twice; given companies; given companies that are also in the queue", (8181, 7784, 397, 0, 382, 0),
                (len(queue), len(placed), len(last), len(queue) - len({row["company_number"] for row in queue}), len(given), len({row["company_number"] for row in given} & {row["company_number"] for row in queue}))))
results.append(("V5 the chances times the symbols, summed and rounded to one decimal", 568.0, round(sum(float(row["chance_at_the_symbols_planned"]) * len(symbols_of(row)) for row in placed), 1)))
spent, taken = set(), 0
for row in queue:
    if len(spent | set(symbols_of(row))) > SYMBOLS:
        break
    spent |= set(symbols_of(row))
    taken += 1
results.append(("V6 the longest stretch from the start that fits 568 different symbols: companies; symbols; and the rows marked as the stretch planned are exactly these", (522, 568, True), (taken, len(spent), [row["in_the_stretch_planned"] for row in queue] == ["yes"] * taken + ["no"] * (len(queue) - taken))))
logs = sorted(HERE.glob("fetch log as it stood at * (copy; the log goes on in the folder of processed data).tsv"))
fetched = [(row["company_number"], row["symbol"]) for row in table(logs[-1]) if float(row["moment"]) >= START_OF_THE_DRAW]
wanted, seen = [], set()
for row in queue:
    for symbol in symbols_of(row):
        if symbol not in seen:
            seen.add(symbol)
            wanted.append((row["company_number"], symbol))
results.append((f"V7 the requests since 13:40 on 2026-11-30 in {logs[-1].name[:38]}: their number is above zero, and they are the first symbols of the queue in its order", (True, True), (len(fetched) > 0, fetched == wanted[:len(fetched)])))

failed = 0
for name, expected, found in results:
    failed += expected != found
    print(f"{'pass' if expected == found else 'FAIL'} | {name} | expected {expected} | found {found}")
print(f"checks {len(results)} | failed {failed} | requests by the queue of the draw in the copy of the fetch log {len(fetched)}")
sys.exit(1 if failed else 0)
