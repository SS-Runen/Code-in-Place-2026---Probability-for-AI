"""Second calculation of the four versions with the csv module only (no pandas, no loader)."""
import csv
from collections import defaultdict
from pathlib import Path

T = Path(__file__).resolve().parent.parent.parent / "Data splits" / "training" / "oregon_health_insurance"
with open(T / "oregonhie_descriptive_vars.csv", newline="") as fh:
    lot = {float(r["person_id"]): (int(float(r["treatment"])), int(float(r["numhh_list"]))) for r in csv.DictReader(fh)}
with open(T / "oregonhie_inperson_vars.csv", newline="") as fh:
    people = list(csv.DictReader(fh))


def value(r, col):
    if col == "high_bp":
        if r["bp_sar_inp"] == "" or r["bp_dar_inp"] == "":
            return None
        return 100.0 if float(r["bp_sar_inp"]) >= 130 or float(r["bp_dar_inp"]) >= 80 else 0.0
    return None if r[col] == "" else float(r[col]) * (100.0 if col in ("any_oop_spending_inp", "needmet_med_inp", "chl_chk_inp") else 1.0)


def diff(cells, weighted):
    s = {1: [0.0, 0.0], 0: [0.0, 0.0]}
    for v, w, t in cells:
        k = w if weighted else 1.0
        s[t][0] += v * k; s[t][1] += k
    return s[1][0] / s[1][1] - s[0][0] / s[0][1]


print("row | plain | within size | weighted | weighted within size")
for row, col in ((7, "bp_sar_inp"), (8, "high_bp"), (9, "tot_med_spend_other_inp"), (10, "any_oop_spending_inp"), (11, "needmet_med_inp"), (12, "chl_chk_inp")):
    cells, by = [], defaultdict(list)
    for r in people:
        v = value(r, col)
        if v is None or r["weight_total_inp"] == "":
            continue
        t, size = lot[float(r["person_id"])]
        c = (v, float(r["weight_total_inp"]), t); cells.append(c); by[size].append(c)
    out = [diff(cells, False)]
    for weighted in (False, True):
        parts = [(diff(c, weighted), sum(x[1] for x in c) if weighted else len(c)) for c in by.values() if any(x[2] == 1 for x in c) and any(x[2] == 0 for x in c)]
        out.append(sum(d * k for d, k in parts) / sum(k for _, k in parts))
    out.insert(2, diff(cells, True))
    print(row, "|", " | ".join(str(round(x, 2)) for x in out))
