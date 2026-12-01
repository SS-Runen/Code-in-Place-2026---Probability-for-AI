"""One-off count (written by the AI, Claude Fable 5.2, on 2026-12-01; decision record, entry 465). Run from the variant folder: python -I -B "<this file>" "$PWD". rows of the company table whose return on assets is very large in size, as a sign of a report that states some numbers in thousands or millions as if they were units. Reads the table row by row; prints counts and a few examples. Output: labels and data only."""
import csv, sys
from pathlib import Path
path = Path(sys.argv[1]) / "Processed data" / "Tables of measures" / "company measures by fiscal year.tsv"
bounds = (10, 100, 1000, 100000)
counts = dict.fromkeys(bounds, 0)
rows = with_ratio = 0
examples = []
with open(path, encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        rows += 1
        if row["C14_return_on_assets"] == "":
            continue
        with_ratio += 1
        size = abs(float(row["C14_return_on_assets"]))
        for bound in bounds:
            counts[bound] += size > bound
        if size > 1000:
            examples.append((size, row["company_number"], row["fiscal_year_end"], row["C01_net_income"], row["C02_total_assets"], row["C11_revenue"]))
print(f"rows {rows} | with a return on assets {with_ratio}")
for bound in bounds:
    print(f"return on assets above {bound} in size | rows {counts[bound]}")
ratio_of_a_scale = sum(1 for size, *_rest in examples if any(abs(size / scale - round(size / scale, 0)) < 1e-9 for scale in (1e3, 1e6)))
for size, company, end, profit, assets, revenue in sorted(examples, reverse=True)[:14]:
    print(f"example | company {company} | {end} | profit {profit} | total assets {assets} | revenue {revenue} | ratio {size:.1f}")
