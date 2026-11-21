"""Second calculation of the twelve plain comparisons with the csv module only (no pandas, no loader)."""
import csv
from pathlib import Path

T = Path(__file__).resolve().parent.parent.parent / "Data splits" / "training"


def rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        yield from csv.DictReader(fh)


def report(row, pairs, scale=1.0):
    a = [v for v, g in pairs if g == 1]; b = [v for v, g in pairs if g == 0]
    print(row, "|", len(a), "|", round(scale * sum(a) / len(a), 2), "|", len(b), "|", round(scale * sum(b) / len(b), 2), "|", round(scale * (sum(a) / len(a) - sum(b) / len(b)), 2))


def illinois(name, column):
    return [(float(r[column]), int(float(r["treat"]))) for r in rows(T / "illinois_wellness" / name) if r[column] != ""]


print("row | n lever | lever | n comparison | comparison | difference")
# rows 2 and 5 are stored as 0 and 100, so they need no scaling
report(1, illinois("biometrics.csv", "systolic_2017")); report(2, illinois("biometrics.csv", "high_bp_2017"))
report(3, illinois("claims.csv", "spend_0816_0717")); report(4, illinois("claims.csv", "nonzero_spend_0816_0717"), 100)
report(5, illinois("claims.csv", "pcp_any_visits_0816_0717")); report(6, illinois("online_surveys.csv", "cursmk_0717"), 100)
drawn = {float(r["person_id"]): int(float(r["treatment"])) for r in rows(T / "oregon_health_insurance" / "oregonhie_descriptive_vars.csv")}
inp = list(rows(T / "oregon_health_insurance" / "oregonhie_inperson_vars.csv"))
col = lambda c: [(float(r[c]), drawn[float(r["person_id"])]) for r in inp if r[c] != ""]
report(7, col("bp_sar_inp"))
report(8, [(1.0 if float(r["bp_sar_inp"]) >= 130 or float(r["bp_dar_inp"]) >= 80 else 0.0, drawn[float(r["person_id"])]) for r in inp if r["bp_sar_inp"] != "" and r["bp_dar_inp"] != ""], 100)
report(9, col("tot_med_spend_other_inp")); report(10, col("any_oop_spending_inp"), 100); report(11, col("needmet_med_inp"), 100); report(12, col("chl_chk_inp"), 100)
