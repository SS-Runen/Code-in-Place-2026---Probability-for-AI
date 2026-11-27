"""Count the filers in each downloaded SEC "frames" file and the filers that two files have in common.

One-off script of the AI for the rulings of 2026-11-25 (decision record, entries 61 to 64). It reads the files
under "Data downloads/SEC frames" and changes nothing. Output: labels and data only.

Run:  python -I -B count_sec_frames.py --folder "<project>/Data downloads/SEC frames" [--cik 320193]
"""
import argparse
import json
from pathlib import Path

MAX_FILE_BYTES = 20_000_000  # a frames file read here is below 1 MB; larger files are skipped and reported
MAX_FILES = 200


def read_frame(path: Path) -> dict:
    """Return {'tag', 'period', 'unit', 'pts', 'by_cik': {cik: value}} for one frames file."""
    with open(path, "rb") as handle:
        raw = handle.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        raise ValueError("file is larger than the limit")
    frame = json.loads(raw)
    return {"tag": frame["tag"], "period": frame["ccp"], "unit": frame["uom"], "pts": frame["pts"],
            "by_cik": {row["cik"]: row["val"] for row in frame["data"]}}


def common_count(first: dict, second: dict) -> int:
    return len(first["by_cik"].keys() & second["by_cik"].keys())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--folder", required=True)
    parser.add_argument("--cik", type=int, default=320193, help="one filer whose values are printed; default Apple Inc.")
    arguments = parser.parse_args()
    frames = {}
    for path in sorted(Path(arguments.folder).glob("frames *.json"))[:MAX_FILES]:
        frame = read_frame(path)
        frames[frame["tag"]] = frame
        print(f"filers | {frame['tag']} | {frame['unit']} | {frame['period']} | pts {frame['pts']} | distinct filers {len(frame['by_cik'])} | value of filer {arguments.cik}: {frame['by_cik'].get(arguments.cik, 'none')}")
    pairs = (("PaymentsForRepurchaseOfCommonStock", "ShareBasedCompensation"),
             ("PaymentsForRepurchaseOfCommonStock", "PaymentsRelatedToTaxWithholdingForShareBasedCompensation"),
             ("PaymentsForRepurchaseOfCommonStock", "StockRepurchasedDuringPeriodShares"),
             ("PaymentsForRepurchaseOfCommonStock", "StockRepurchasedAndRetiredDuringPeriodShares"),
             ("StockRepurchasedDuringPeriodShares", "StockIssuedDuringPeriodSharesShareBasedCompensation"),
             ("StockRepurchasedDuringPeriodShares", "ShareBasedCompensationArrangementByShareBasedPaymentAwardEquityInstrumentsOtherThanOptionsVestedInPeriod"),
             ("ShareBasedCompensation", "PaymentsRelatedToTaxWithholdingForShareBasedCompensation"))
    for first, second in pairs:
        if first in frames and second in frames:
            print(f"filers in both | {first} | {second} | {common_count(frames[first], frames[second])}")
    cash = frames.get("PaymentsForRepurchaseOfCommonStock")
    if cash:
        shares_any = set()
        for tag in ("StockRepurchasedDuringPeriodShares", "StockRepurchasedAndRetiredDuringPeriodShares"):
            shares_any |= frames[tag]["by_cik"].keys() if tag in frames else set()
        issued_any = set()
        for tag in ("StockIssuedDuringPeriodSharesShareBasedCompensation", "StockIssuedDuringPeriodSharesRestrictedStockAwardGross", "StockIssuedDuringPeriodSharesStockOptionsExercised", "ShareBasedCompensationArrangementByShareBasedPaymentAwardEquityInstrumentsOtherThanOptionsVestedInPeriod"):
            issued_any |= frames[tag]["by_cik"].keys() if tag in frames else set()
        print(f"filers with buyback cash | {len(cash['by_cik'])}")
        print(f"of these, with a count of shares bought back under either tag | {len(cash['by_cik'].keys() & shares_any)}")
        print(f"of these, with a count of shares bought back and a count of shares issued to staff under any of four tags | {len(cash['by_cik'].keys() & shares_any & issued_any)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
