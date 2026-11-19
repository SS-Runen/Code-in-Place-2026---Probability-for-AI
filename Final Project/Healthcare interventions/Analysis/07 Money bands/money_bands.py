"""Bands for "about the same" on the two money outcomes: 10% of the overall average (student's order, 2026-11-19).

Illinois: the average of spend_0816_0717 over the training rows with a value, all groups together; the group
column is not read. Unweighted. Oregon: the whole-sample average printed in the codebook, which the student named.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent.parent / "Data pipeline"))
import health_data as hd

x = hd.load_training("illinois_wellness", "claims.csv")["spend_0816_0717"].dropna()
print("Illinois rows with a value", len(x), "| overall average, dollars a month", round(float(x.mean()), 2), "| band, 10 percent", round(float(x.mean()) / 10, 2))
OREGON_CODEBOOK_AVERAGE = 613.2
print("Oregon codebook average, dollars a year", OREGON_CODEBOOK_AVERAGE, "| band, 10 percent", round(OREGON_CODEBOOK_AVERAGE / 10, 2))

# Added after the student's decision to weight Illinois spending by months of coverage (record entry 81):
# the overall average with that weighting, all groups together, for a possible recalculation of the band.
d = hd.load_training("illinois_wellness", "claims.csv")[["spend_0816_0717", "covg_0816_0717"]].dropna()
weighted_average = float((d.spend_0816_0717 * d.covg_0816_0717).sum() / d.covg_0816_0717.sum())
print("Illinois overall average weighted by months of coverage, dollars a month", round(weighted_average, 2), "| band, 10 percent", round(weighted_average / 10, 2), "| rows", len(d))
