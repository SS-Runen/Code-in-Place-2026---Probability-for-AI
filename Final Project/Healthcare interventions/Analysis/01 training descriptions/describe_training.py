"""Non-outcome descriptions of the training copies. Reads data only through health_data. No outcome value is tabulated: outcome columns get counts of present/missing only."""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent.parent / "Data pipeline"))   # found from this file's place, so the script runs on any computer
import pandas as pd
import health_data as hd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 200)

def num(df, cols):
    """n, missing and spread of numeric columns. Pure."""
    d = df[cols].describe().T[["count", "mean", "min", "25%", "50%", "75%", "max"]]
    d.insert(1, "missing", len(df) - d["count"])
    return d.round(2)

def present(df, cols):
    """Counts of present and missing values, no values shown. Pure."""
    return pd.DataFrame({"present": df[cols].notna().sum(), "missing": df[cols].isna().sum()})

def counts(df, col, value_labels=None):
    c = df[col].value_counts(dropna=False).sort_index()
    if value_labels and col in value_labels:
        c.index = [f"{k} = {value_labels[col].get(str(int(k)) if pd.notna(k) else k, '')}" if pd.notna(k) else "missing" for k in c.index]
    return c

print("=== A1 uganda_hiv_retesting aim3trial_final.csv")
u = hd.load_training("uganda_hiv_retesting", "aim3trial_final.csv"); _, vl = hd.labels("uganda_hiv_retesting", "aim3trial_final.csv")
print("rows", len(u)); print(counts(u, "studygroup", vl).to_string()); print(counts(u, "sex", vl).to_string())
print(num(u, ["ageyrs", "numhivtests", "moneymade1week", "travelcost"]).to_string())
print(counts(u, "smoke", vl).to_string()); print(counts(u, "consumealcohol", vl).to_string())
print("outcome columns, present/missing only"); print(present(u, ["Mo3retest", "Mo6retest", "Mo3Mo6retest"]).to_string())

print("=== A2 in_it_to_quit I2Q_Tables_Data.csv")
q = hd.load_training("in_it_to_quit", "I2Q_Tables_Data.csv"); _, vl = hd.labels("in_it_to_quit", "I2Q_Tables_Data.csv")
print("rows", len(q)); print(counts(q, "treatment", vl).to_string())
print(num(q, ["a_age", "b_smk_quit_times", "female", "married", "hh_income_0to10", "hh_income_10to30", "hh_income_30to50", "hh_income_50to", "educ_high", "b_cig20perday", "b_fager_test_low", "b_fager_test_lowmod", "b_fager_test_mod", "b_fager_test_high", "quit_more_year"]).to_string())
print("outcome columns, present/missing only"); print(present(q, ["urine_2m_pass", "urine_6m_pass"]).to_string())

print("=== A3 cares_philippines cares6m.combined4_preanalysis.csv")
c = hd.load_training("cares_philippines", "cares6m.combined4_preanalysis.csv"); _, vl = hd.labels("cares_philippines", "cares6m.combined4_preanalysis.csv")
print("rows", len(c)); print(counts(c, "group3").to_string()); print(counts(c, "old_new").to_string()); print(counts(c, "no_analysis").to_string())
print(num(c, ["age", "female", "perday", "perweek", "everyday", "tried_quit", "want_quit", "so_addicted"]).to_string())
print("outcome and follow-up columns, present/missing only"); print(present(c, ["found", "tooktest", "passedtest"]).to_string())

print("=== B oregon_health_insurance inperson + descriptive")
i = hd.load_training("oregon_health_insurance", "oregonhie_inperson_vars.csv"); _, vli = hd.labels("oregon_health_insurance", "oregonhie_inperson_vars.csv")
d = hd.load_training("oregon_health_insurance", "oregonhie_descriptive_vars.csv")
print("inperson rows", len(i), "unique person_id", i.person_id.nunique(), "descriptive rows", len(d), "unique person_id", d.person_id.nunique())
m = i.merge(d[["person_id", "household_id", "treatment", "numhh_list", "birthyear_list", "female_list", "english_list", "zip_msa_list"]], on="person_id", how="left", validate="one_to_one")
print("merged rows", len(m), "without descriptive row", int(m.treatment.isna().sum()))
print(counts(m, "in_data_inp").to_string()); print(counts(m, "sample_resp_inp").to_string())
r = m[m.sample_resp_inp == 1]
print("responded rows", len(r), "households", r.household_id.nunique())
print("design: lottery selection x household size on list, responders"); print(pd.crosstab(r.numhh_list, r.treatment, margins=True).to_string())
print("starting characteristics, responders"); print(num(r, ["age_inp", "birthyear_list", "female_list", "english_list", "zip_msa_list", "weight_total_inp", "hbp_dx_pre_lottery_inp", "dia_dx_pre_lottery_inp", "chl_dx_pre_lottery_inp", "dep_dx_pre_lottery_inp", "ast_dx_pre_lottery_inp", "emp_dx_pre_lottery_inp", "ami_dx_pre_lottery_inp", "chf_dx_pre_lottery_inp", "cancer_dx_pre_lottery_inp", "kid_dx_pre_lottery_inp"]).to_string())
print(counts(r, "gender_inp", vli).to_string()); print(counts(r, "edu_inp", vli).to_string())
print("habit column (measured after the lottery), all groups together"); print(counts(r, "smk_curr_inp", vli).to_string())
print("outcome columns, present/missing only, responders"); print(present(r, ["bp_sar_inp", "bp_dar_inp", "a1c_inp", "chl_inp", "hdl_inp", "bmi_inp", "cvd_risk_point_inp", "phqtot_inp", "health_last12_inp", "ins_any_inp", "tot_med_spend_other_inp", "any_oop_spending_inp", "doc_num_incl_probe_inp"]).to_string())
both = r[r.bp_sar_inp.notna() & r.smk_curr_inp.notna()]
print("responders with blood pressure and smoking answer", len(both))

print("=== C1 kenya_malaria_subsidy ACT_AllMain_FINAL_pub.csv")
k = hd.load_training("kenya_malaria_subsidy", "ACT_AllMain_FINAL_pub.csv")
print("rows", len(k), "unique householdid", k.householdid.nunique())
print("design: price x any RDT voucher"); print(pd.crosstab(k.coartemprice, k.rdt_any, margins=True).to_string())
print(counts(k, "checklistonly").to_string())
print(num(k, ["head_fem", "B_head_age", "head_edu", "head_lit", "B_hh_size", "head_acres", "B_dist_km", "dist_clinic", "num_bednets", "B_heard_act", "B_mal_episode", "B_mal_ct", "B_antimal_cost"]).to_string())
print("outcome columns, present/missing only"); print(present(k, ["sought_treat", "used_act", "used_rdt", "num_actv", "rdt_pos", "E_tabJ_illness"]).to_string())

print("=== C2 rand_hie_extract RandHIE.csv")
h = hd.load_training("rand_hie_extract", "RandHIE.csv")
print("columns", list(h.columns)); print("rows", len(h), "persons (zper)", h.zper.nunique())
p = h.groupby("zper").agg(plan=("plan", "first"), coins=("coins", "first"), years=("year", "nunique"), site=("site", "first"))
print("persons with more than one coins value", int((h.groupby("zper").coins.nunique() > 1).sum()), "with more than one plan", int((h.groupby("zper").plan.nunique() > 1).sum())); print("persons by coinsurance percent"); print(p.coins.value_counts().sort_index().to_string())
print("person-years by coinsurance percent"); print(h.coins.value_counts().sort_index().to_string())
print("persons by number of years"); print(p.years.value_counts().sort_index().to_string())
print("persons by site"); print(p.site.value_counts().sort_index().to_string())
print(num(h, ["xage", "female", "black", "income", "educdec", "child", "fchild", "lfam", "hlthg", "hlthf", "hlthp", "physlm", "disea"]).to_string())
print("missing values per column (columns with any)"); print(h.isna().sum()[lambda s: s > 0].to_string())

print("=== D nhanes_2017_2018")
mo = hd.load_training("nhanes_2017_2018", "NHANES_2017_2018_MORT_2019_PUBLIC.dat"); co = hd.load_training("nhanes_2017_2018", "COT_J.csv")
print("mortality rows", len(mo), "cotinine rows", len(co)); print("eligstat"); print(mo.eligstat.value_counts(dropna=False).sort_index().to_string())
e = mo[mo.eligstat == 1].merge(co, left_on="seqn", right_on="SEQN", how="left")
print("eligible adults", len(e), "with cotinine value", int(e.LBXCOT.notna().sum()))
print(num(e, ["LBXCOT"]).to_string()); print("cotinine quantiles"); print(e.LBXCOT.quantile([.1, .25, .5, .6, .7, .75, .8, .9, .95, .99]).round(3).to_string())
print("cotinine above 10 ng/mL", int((e.LBXCOT > 10).sum()), "at or below", int((e.LBXCOT <= 10).sum()))
print("comment code LBDCOTLC"); print(e.LBDCOTLC.value_counts(dropna=False).sort_index().to_string())
print("outcome columns, present/missing only"); print(present(e, ["mortstat", "permth_int", "permth_exm"]).to_string())
