"""How much could the $1000 rule of the Oregon column tot_med_spend_other_inp matter?

Asked for by the student on 2026-11-19. Reads the training copy of the in-person file through health_data.
All lottery groups are taken together: nothing is split by group, and the lottery column is not read.
The file does not mark which answers were given as a range, so the rows changed by the rule cannot be counted.
What can be counted is how much of the column lies at or above $1000, which bounds the possible effect.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent.parent / "Data pipeline"))
import health_data as hd

d = hd.load_training("oregon_health_insurance", "oregonhie_inperson_vars.csv")[["sample_resp_inp", "tot_med_spend_other_inp"]]
x = d.loc[d.sample_resp_inp == 1, "tot_med_spend_other_inp"].dropna()
n, total = len(x), float(x.sum())
print("responders with a value", n)
for label, mask in (("exactly 0", x == 0), ("1 to 100", (x > 0) & (x <= 100)), ("101 to 500", (x > 100) & (x <= 500)), ("501 to 999", (x > 500) & (x < 1000)),
                    ("exactly 1000", x == 1000), ("above 1000", x > 1000)):
    print(label, "| rows", int(mask.sum()), "| percent of rows", round(100 * mask.mean(), 1), "| percent of all dollars", round(100 * float(x[mask].sum()) / total, 1))
print("at or above 1000 | percent of rows", round(100 * (x >= 1000).mean(), 1), "| percent of all dollars", round(100 * float(x[x >= 1000].sum()) / total, 1))
print("largest value as percent of all dollars", round(100 * float(x.max()) / total, 2))
print("average divided by median of the non-zero values", round(float(x[x > 0].mean() / x[x > 0].median()), 1))
