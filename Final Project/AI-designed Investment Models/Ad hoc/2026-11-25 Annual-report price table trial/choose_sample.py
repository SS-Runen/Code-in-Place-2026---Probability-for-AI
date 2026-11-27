"""Choose a sample of annual reports of companies that left an exchange or ended registration a year later.

One-off script of the AI (decision record, entry 118). From the SEC's index of the first quarter of 2008 it takes the
companies that filed a form 10-K; from the index of the first quarter of 2009 the companies that filed a form 25,
25-NSE, 15-12B or 15-12G. Companies in both lists are ordered by a keyed SHA-256 of a seed text and the company
number, and the first N are printed. No random generator and no clock is used; nobody picks by hand.

Run:  python -I -B choose_sample.py --index-2008 <form.gz> --index-2009 <form.gz> --seed "<text>" --count 20
Output: labels and data only; the sample as tab-separated lines "company number, name, date filed, path".
"""
import argparse
import gzip
import hashlib

MAX_LINES = 5_000_000
LEAVING_FORMS = ("25", "25-NSE", "15-12B", "15-12G")


def index_rows(path: str):
    """Yield (form, name, company number, date, path) from an index file by form type (fixed-width columns)."""
    started = False
    with gzip.open(path, "rt", encoding="latin-1") as handle:
        for number, line in enumerate(handle):
            if number > MAX_LINES:
                raise ValueError("the index has more lines than the limit")
            if line.startswith("-----"):
                started = True
                continue
            if started and line.strip():
                parts = line.rstrip().split()
                yield line[:12].strip(), line[12:74].strip(), parts[-3], parts[-2], parts[-1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--index-2008", required=True)
    parser.add_argument("--index-2009", required=True)
    parser.add_argument("--seed", required=True)
    parser.add_argument("--count", type=int, default=20)
    arguments = parser.parse_args()
    annual = {}
    for form, name, company, date, path in index_rows(arguments.index_2008):
        if form == "10-K" and company not in annual:
            annual[company] = (name, date, path)
    leaving = {company for form, _name, company, _date, _path in index_rows(arguments.index_2009) if form in LEAVING_FORMS}
    both = sorted(set(annual) & leaving, key=lambda company: hashlib.sha256(f"{arguments.seed}|{company}".encode("utf-8")).hexdigest())
    print(f"# companies with a 10-K in 2008 Q1 | {len(annual)} | companies with a leaving form in 2009 Q1 | {len(leaving)} | in both | {len(both)} | sample | {min(arguments.count, len(both))}")
    for company in both[:arguments.count]:
        name, date, path = annual[company]
        print(f"{company}\t{name}\t{date}\t{path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
