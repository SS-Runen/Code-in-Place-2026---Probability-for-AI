"""Second calculation of parts 1 and 4 with the csv module only."""
import csv
from pathlib import Path

T = Path(__file__).resolve().parent.parent.parent / "Data splits" / "training" / "illinois_wellness"
print("row | eligible with a value, all | control with a value, all")
for row, f, col in ((1, "biometrics.csv", "systolic_2017"), (2, "biometrics.csv", "high_bp_2017"), (3, "claims.csv", "spend_0816_0717"), (4, "claims.csv", "nonzero_spend_0816_0717"),
                    (5, "claims.csv", "pcp_any_visits_0816_0717"), (6, "online_surveys.csv", "cursmk_0717")):
    n = {1: [0, 0], 0: [0, 0]}
    with open(T / f, newline="") as fh:
        for r in csv.DictReader(fh):
            t = int(float(r["treat"])); n[t][1] += 1; n[t][0] += r[col] != ""
    print(row, "|", n[1][0], n[1][1], round(100 * n[1][0] / n[1][1], 1), "|", n[0][0], n[0][1], round(100 * n[0][0] / n[0][1], 1))
s = {1: [0.0, 0.0], 0: [0.0, 0.0]}
with open(T / "claims.csv", newline="") as fh:
    for r in csv.DictReader(fh):
        if r["spend_0816_0717"] != "" and r["covg_0816_0717"] != "":
            t = int(float(r["treat"])); w = float(r["covg_0816_0717"]); s[t][0] += float(r["spend_0816_0717"]) * w; s[t][1] += w
print("weighted spending | eligible", round(s[1][0] / s[1][1], 2), "| control", round(s[0][0] / s[0][1], 2), "| difference", round(s[1][0] / s[1][1] - s[0][0] / s[0][1], 2))
