"""Count which series of the BEA's monthly flat file belong to which tables of personal consumption expenditures.

One-off script of the AI (decision record, entry 77). Reads the three BEA files line by line and changes nothing.
Output: labels and data only.

Run:  python -I -B count_bea_monthly_series.py --folder "<project>/Data downloads/BEA"
"""
import argparse
import collections
import csv
from pathlib import Path

MAX_LINES = 5_000_000
TABLE_PREFIXES = ("T203", "T204", "T205", "T208")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--folder", required=True)
    arguments = parser.parse_args()
    folder = Path(arguments.folder)
    first_period: dict[str, str] = {}
    last_period: dict[str, str] = {}
    lines = 0
    with open(folder / "NipaDataM.txt", newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.reader(handle)
        next(reader)
        for row in reader:
            lines += 1
            if lines > MAX_LINES:
                print("stopped | more lines than the limit")
                break
            code, period = row[0], row[1]
            if code not in first_period or period < first_period[code]:
                first_period[code] = period
            if code not in last_period or period > last_period[code]:
                last_period[code] = period
    print(f"monthly file | data lines {lines} | distinct series {len(first_period)}")
    titles = {}
    with open(folder / "TablesRegister.txt", newline="", encoding="utf-8", errors="replace") as handle:
        for row in csv.DictReader(handle):
            titles[row["TableId"]] = row["TableTitle"]
    per_table = collections.defaultdict(set)
    labels = {}
    with open(folder / "SeriesRegister.txt", newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle)
        code_field = reader.fieldnames[0]
        for row in reader:
            code = row[code_field]
            labels[code] = row.get("SeriesLabel", "")
            for table_and_line in (row.get("TableId:LineNo") or "").split("|"):
                table = table_and_line.split(":")[0]
                if table.startswith(TABLE_PREFIXES):
                    per_table[table].add(code)
    for table in sorted(per_table):
        codes = per_table[table]
        monthly = sorted(code for code in codes if code in first_period)
        starts = sorted({first_period[code] for code in monthly})
        print(f"table | {table} | {titles.get(table, '')[:95]} | series {len(codes)} | of these in the monthly file {len(monthly)} | first months {starts[:3]} | last month {max((last_period[code] for code in monthly), default='-')}")
    consumption = sorted(code for code, label in labels.items() if code in first_period and "ersonal consumption expenditures" in label)
    print(f"series in the monthly file whose label names personal consumption expenditures | {len(consumption)}")
    for code in consumption[:12]:
        print(f"example | {code} | {labels[code][:110]} | {first_period[code]} to {last_period[code]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
