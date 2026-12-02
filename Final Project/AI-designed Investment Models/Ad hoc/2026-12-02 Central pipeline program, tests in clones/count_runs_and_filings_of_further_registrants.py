"""What the column filings_with_this_name of `Processed data/Statement files joined/further registrants matched by name.tsv` counts, for three names. Labels and data only; reads, writes nothing.

Written by the AI (Claude Opus 5.5) on 2026-12-02 (decision record, entry 511), after the end-to-end run of `General tools/run_pipeline.py` in a clone showed this table differing from the table in force.
`General tools/join_statement_files.py` adds 1 for each run of consecutive value rows of one filing (adsh) and one name of a further registrant (coreg), in the order of the
quarterly tables `Processed data/Statement files/labelled items <quarter>.tsv.gz`. This program counts those runs the same way, and the different filings, in the five quarters
whose statement files are no longer on this computer (2010q2 to 2011q2) and in all quarters on disk. Run from the variant folder.
"""
import csv
import gzip
from pathlib import Path

SOURCE = Path("Processed data/Statement files")
NAMES = [("2969", "NoncontrollingInterest"), ("2969", "ParentCompany"), ("4962", "ParentCompany")]
FIVE = ["2010q2", "2010q3", "2010q4", "2011q1", "2011q2"]


def count(quarters: list[str]) -> dict:
    runs, filings = {name: 0 for name in NAMES}, {name: set() for name in NAMES}
    for quarter in quarters:
        with gzip.open(SOURCE / f"labelled items {quarter}.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
            previous = None
            for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                if not row["coreg"]:
                    continue
                key = (row["adsh"], row["coreg"])
                if key == previous:
                    continue
                previous = key
                slot = (row["cik"], row["coreg"])
                if slot in runs:
                    runs[slot] += 1
                    filings[slot].add(row["adsh"])
    return {name: (runs[name], len(filings[name])) for name in NAMES}


if __name__ == "__main__":
    every = sorted(path.name[len("labelled items "):-len(".tsv.gz")] for path in SOURCE.glob("labelled items *.tsv.gz"))
    in_force = {}
    with open("Processed data/Statement files joined/further registrants matched by name.tsv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
            in_force[(row["filer_company_number"], row["name_of_the_further_registrant_in_the_value_rows"])] = row["filings_with_this_name"]
    for quarters, label in ((FIVE, "the five quarters 2010q2 to 2011q2"), (every, "all quarters on disk")):
        for (filer, name), (runs, filings) in count(quarters).items():
            print(f"{label} | quarters {len(quarters)} | filer {filer} | name {name} | runs, as the join counts them {runs} | different filings {filings}")
    for filer, name in NAMES:
        print(f"table in force | filer {filer} | name {name} | filings_with_this_name {in_force.get((filer, name), 'no row')}")
