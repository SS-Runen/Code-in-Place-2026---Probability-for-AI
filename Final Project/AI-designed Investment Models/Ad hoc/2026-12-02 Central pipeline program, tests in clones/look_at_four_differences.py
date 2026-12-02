"""The rows that differ between a table rebuilt in the clone by `General tools/run_pipeline.py all --set-aside` and the table in force, for the four tables that the comparison of 09:53 on 2026-12-02 (`Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/clone_test.py compare`) did not cover. Labels and data only; reads, writes nothing.

Written by the AI (Claude Opus 5.5) on 2026-12-02, before the clone was deleted (decision record, entries 510 to 512).
For each table: the rows only in force and only in the clone, how many name a company of the list of companies left out (in one of the first four cells), and up to 6 of each side.
Then, for the further registrants: the count that `General tools/join_statement_files.py` writes into the column filings_with_this_name (runs of consecutive value rows of one filing and one name, read in the order of the quarterly tables), for three names, in the five quarters whose statement files are no longer on this computer (2010q2 to 2011q2) and in all quarters of this computer.
Usage: look_at_four_differences.py VARIANT_OF_THIS_COMPUTER CLONE_VARIANT
"""
import csv
import gzip
import hashlib
import sys
from pathlib import Path

TABLES = ["Processed data/Commitments/candidate facts.tsv.gz", "Processed data/Commitments/tags in the wide net not chosen.tsv",
          "Processed data/Statement files joined/further registrants matched by name.tsv", "Processed data/Essential items/states by company.tsv"]


def lines_of(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        for line in handle:
            yield line.rstrip("\n")


def digest(line: str) -> bytes:
    return hashlib.blake2b(line.encode("utf-8"), digest_size=12).digest()


def main(variant: Path, clone: Path) -> None:
    with open(variant / "Companies left out of the collection.tsv", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle, delimiter="\t"))
    header = rows[0]
    number_column = next(i for i, name in enumerate(header) if "number" in name.lower() or name.lower() in ("cik", "company"))
    left_out = {row[number_column].strip().lstrip("0") for row in rows[1:] if len(row) > number_column}
    print(f"list of companies left out | column {header[number_column]} | companies {len(left_out)}")
    for table in TABLES:
        in_force = {}
        for line in lines_of(variant / table):
            in_force.setdefault(digest(line), line if len(in_force) < 10 ** 7 else "")
        only_clone, seen = [], set()
        for line in lines_of(clone / table):
            key = digest(line)
            seen.add(key)
            if key not in in_force:
                only_clone.append(line)
        only_force = [line for key, line in in_force.items() if key not in seen]
        for side, lines in (("only in force", only_force), ("only in the clone", only_clone)):
            with_left_out = sum(1 for line in lines if any(cell.strip().lstrip("0") in left_out for cell in line.split("\t")[:4]))
            print(f"table | {table} | {side} {len(lines)} | naming a company left out in one of the first four cells {with_left_out}")
            for line in lines[:6]:
                print(f"  {side} | {line[:300]}")
    source = variant / "Processed data" / "Statement files"
    all_quarters = sorted(path.name[len("labelled items "):-len(".tsv.gz")] for path in source.glob("labelled items *.tsv.gz"))
    for quarters, label in ((["2010q2", "2010q3", "2010q4", "2011q1", "2011q2"], "the five quarters without a statement file on this computer"), (all_quarters, "all quarters of this computer")):
        runs = {("2969", "NoncontrollingInterest"): 0, ("2969", "ParentCompany"): 0, ("4962", "ParentCompany"): 0}
        for quarter in quarters:
            with gzip.open(source / f"labelled items {quarter}.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
                previous = None
                for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                    if not row["coreg"]:
                        continue
                    key = (row["adsh"], row["coreg"])
                    if key == previous:
                        continue
                    previous = key
                    if (row["cik"], row["coreg"]) in runs:
                        runs[(row["cik"], row["coreg"])] += 1
        print(f"further registrants | filings_with_this_name as the join counts it | {label} | quarters {len(quarters)} | " + " | ".join(f"{filer} {name} {count}" for (filer, name), count in runs.items()))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
