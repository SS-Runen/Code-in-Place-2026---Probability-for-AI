"""Second count with the csv module only (no pandas, no loader), reading the training copies as text."""
import csv, collections
from pathlib import Path
T = str(Path(__file__).resolve().parent.parent.parent / "Data splits" / "training") + "/"   # found from this file's place, so the script runs on any computer
def tally(path, key, keep=lambda r: True):
    c = collections.Counter()
    with open(T + path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if keep(r): c[key(r)] += 1
    return sorted(c.items())
print("uganda studygroup", tally("uganda_hiv_retesting/aim3trial_final.csv", lambda r: r["studygroup"]))
print("i2q treatment", tally("in_it_to_quit/I2Q_Tables_Data.csv", lambda r: r["treatment"]))
print("cares group3", tally("cares_philippines/cares6m.combined4_preanalysis.csv", lambda r: r["group3"]))
print("cares tooktest present", tally("cares_philippines/cares6m.combined4_preanalysis.csv", lambda r: r["tooktest"] != ""))
print("kenya price x rdt_any", tally("kenya_malaria_subsidy/ACT_AllMain_FINAL_pub.csv", lambda r: (r["coartemprice"], r["rdt_any"])))
print("rand person-years by coins", tally("rand_hie_extract/RandHIE.csv", lambda r: r["coins"]))
persons = {}
with open(T + "rand_hie_extract/RandHIE.csv", newline="") as f:
    for r in csv.DictReader(f): persons.setdefault(r["zper"], set()).add(r["coins"])
print("rand persons", len(persons), "by coins", sorted(collections.Counter(next(iter(v)) for v in persons.values()).items()), "multi", sum(len(v) > 1 for v in persons.values()))
desc = {}
with open(T + "oregon_health_insurance/oregonhie_descriptive_vars.csv", newline="") as f:
    for r in csv.DictReader(f): desc[float(r["person_id"])] = (r["numhh_list"], r["treatment"])
c = collections.Counter(); smk = collections.Counter(); both = 0
with open(T + "oregon_health_insurance/oregonhie_inperson_vars.csv", newline="") as f:
    for r in csv.DictReader(f):
        if float(r["sample_resp_inp"] or 0) == 1:
            c[desc[float(r["person_id"])]] += 1; smk[r["smk_curr_inp"]] += 1
            both += (r["bp_sar_inp"] != "" and r["smk_curr_inp"] != "")
print("oregon responders numhh x treatment", sorted(c.items()), "total", sum(c.values()))
print("oregon smk_curr_inp", sorted(smk.items()), "bp and smoking present", both)
cot = {}
with open(T + "nhanes_2017_2018/COT_J.csv", newline="") as f:
    for r in csv.DictReader(f): cot[int(float(r["SEQN"]))] = r["LBXCOT"]
n = w = hi = 0
with open(T + "nhanes_2017_2018/NHANES_2017_2018_MORT_2019_PUBLIC.dat") as f:
    for line in f:
        if line[14] == "1":
            n += 1; v = cot.get(int(line[0:6]), "")
            w += v != ""; hi += (v != "" and float(v) > 10)
print("nhanes eligible", n, "with cotinine", w, "above 10", hi)
