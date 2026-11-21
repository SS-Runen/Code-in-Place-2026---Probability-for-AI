"""The list of measures that can be used to calculate or infer the effect of a lever, per dataset.

This file holds judgement, not computation: which columns are named, and how each one is sorted.
The sorting was done by the AI (Claude) on 2026-11-19 from the column labels in the schema files and
from the documentation named in DATASETS below. list_effectiveness_measures.py checks that every
column exists and counts how many training rows have a value in it.

Each measure is (dataset, file, column, family, how, when, note).

family  what the column tells
    lever     what the study changed, by chance
    taken up  whether the person took what was offered
    habit     the behaviour itself
    health    state of health
    cost      money: to the person, to the payer, or of the programme
    access    reaching and using care
    quality   whether the care was the right care, or was rated well
    work      work measures (Illinois only)
    feature   who the person is; used to describe groups, not as an outcome

how     where the value comes from
    design    set by the study
    record    clinic, shop, claims, employer, state or death records
    test      laboratory test or measuring device
    reported  the person's own answer
    mixed     calculated by the study team from more than one of the above

when    relative to the lever
    design, before, after
    unknown   one value per person, and the documentation does not say when it was taken

note    a description added by the AI, used when the file has no label for the column or when the
        label alone would mislead. Empty when the label in the file is enough.
"""
from __future__ import annotations

MAX_MEASURES = 2000   # explicit bound on the length of the list built below

# Lever kinds, in the order used in the tables.
LEVER_KINDS = (
    "reward for a healthy action",
    "own money at stake, lost on failure (self-chosen penalty)",
    "price at the point of care",
    "coverage given or withheld",
    "no lever (survey)",
)

# dataset -> (title, lever kinds, design text, source and how far it was checked)
DATASETS: dict[str, dict] = {
    "uganda_hiv_retesting": {
        "title": "Uganda HIV retesting trial (Chamie et al., 2021)",
        "kinds": ("reward for a healthy action", "own money at stake, lost on failure (self-chosen penalty)"),
        "design": "Adults at increased risk of HIV were put by chance into three groups. Control: no payment for retesting. "
                  "Incentive: US$7 for retesting at 3 months and US$7 at 6 months. Deposit: the option to deposit US$6 of one's own money at the start "
                  "and at 3 months; a deposit was returned with interest on retesting and lost otherwise. Making a deposit was voluntary.",
        "source": "Abstract of Chamie et al. (2021), PMID 33945526, read on 2026-11-19 through the fetch tool, which returns a summary made by a small model. "
                  "Group sizes and the retesting counts in the whole file equal the published ones (manifest).",
    },
    "in_it_to_quit": {
        "title": "In It To Quit, U.S. Medicaid smokers (Anderson et al., 2021)",
        "kinds": ("reward for a healthy action", "own money at stake, lost on failure (self-chosen penalty)"),
        "design": "Smokers were put by chance into usual care or one of three groups. All three groups received financial incentives for two months. "
                  "'Rewards Only' had nothing more. 'Commitment' had the option to start a deposit contract with the incentive earnings after the incentives ended. "
                  "'Pre-commitment' had the option to commit earned incentives in advance to such a contract. So no group risked money it had before the study.",
        "source": "Abstract of Anderson et al. (2021), PMID 34306224, read on 2026-11-19 through the fetch tool's summary. What the incentives were paid for, and the amounts, "
                  "were not read. The abstract also reports a 12-month outcome; the file on disk holds 2 and 6 months only.",
    },
    "cares_philippines": {
        "title": "CARES commitment contract, Philippines (Giné, Karlan and Zinman, 2010)",
        "kinds": ("own money at stake, lost on failure (self-chosen penalty)",),
        "design": "Smokers were put by chance into three groups: offered the CARES contract, given cue cards, or neither. CARES is a voluntary savings account: "
                  "the smoker deposits money for six months, then takes a urine test for nicotine and cotinine; on a pass the money is returned, on a fail it goes to charity.",
        "source": "Abstract on the journal page (American Economic Journal: Applied Economics 2(4)), read on 2026-11-19 through the fetch tool's summary. "
                  "Group coding of `group3` was confirmed earlier from the data and the replication script (manifest).",
    },
    "illinois_wellness": {
        "title": "Illinois Workplace Wellness Study (Jones, Molitor and Reif, 2019)",
        "kinds": ("reward for a healthy action",),
        "design": "University employees were put by chance into a group eligible for a two-year workplace wellness programme with financial incentives (`treat` = 1) "
                  "or a control group. The programme parts named in the files are a biometric screening, an online health risk assessment (HRA) and wellness activities. "
                  "The reward is for taking part, not for a health result. The six public files cannot be linked to each other, so each file is analysed on its own.",
        "source": "Abstract of Jones, Molitor and Reif (2019), PMID 31564754, read on 2026-11-19 through the fetch tool's summary (it says eligibility and financial incentives "
                  "were assigned at random at the individual level), and the repository's two README files, read in full. The incentive amounts are not in the public files.",
    },
    "oregon_health_insurance": {
        "title": "Oregon Health Insurance Experiment",
        "kinds": ("coverage given or withheld",),
        "design": "Low-income uninsured adults who signed up were drawn by lottery for the chance to apply for Medicaid. The draw did not depend on any habit. "
                  "Selection was random only given the number of household members on the list. Being drawn is not the same as being covered: enrolment is in the state programs file.",
        "source": "Starting guide in the data folder, read earlier (manifest). The full user guide and the codebooks were not read.",
    },
    "kenya_malaria_subsidy": {
        "title": "Kenya malaria drug subsidy trial (Cohen, Dupas and Schaner, 2015)",
        "kinds": ("price at the point of care",),
        "design": "Households were given by chance a price for the malaria drug (ACT) at the study shop: 40, 60, 100 or 500 Kenyan shillings for an adult dose. "
                  "Crossed with the price, some households received vouchers for a rapid diagnostic test (free, at 15 shillings, or at 15 shillings with a rebate). "
                  "The households at 500 shillings received no test voucher.",
        "source": "Column labels and the Readme PDF in the data folder, read on 2026-11-19. The Readme does not say which price is the unsubsidised one. "
                  "If it is 500 shillings, as the AI recalls from the paper without having re-read it, the other prices are subsidies of 92%, 88% and 80% (1 - price/500).",
    },
    "rand_hie_extract": {
        "title": "RAND Health Insurance Experiment, teaching extract",
        "kinds": ("price at the point of care",),
        "design": "Families were put by chance into insurance plans that differ in the share of the bill the family pays (`coins`: 0, 25, 50 or 95 percent; "
                  "the value 100 is also in the file and its meaning was not looked up) and in the yearly limit on what the family pays.",
        "source": "Variable descriptions from the documentation of the R package sampleSelection, read on 2026-11-19 through the fetch tool. The file itself has no labels. "
                  "The documentation does not say when the health measures were taken; list_effectiveness_measures.py checks whether they change within a person.",
    },
    "nhanes_2017_2018": {
        "title": "NHANES 2017-2018 with linked death records",
        "kinds": ("no lever (survey)",),
        "design": "A national survey with blood tests, linked to death records. Nothing was assigned by chance, so differences between groups are associations, "
                  "not effects of a lever.",
        "source": "NCHS file documentation named in the manifest.",
    },
}


def _years(stem: str, years: tuple[str, ...], sep: str = "_") -> list[str]:
    """Column names stem + sep + year. Pure."""
    return [f"{stem}{sep}{y}" for y in years]


def build_measures() -> list[tuple[str, str, str, str, str, str, str]]:
    """The whole list. Pure: the result depends on nothing outside this function and the helper above."""
    m: list[tuple[str, str, str, str, str, str, str]] = []

    def add(dataset: str, file: str, family: str, how: str, when: str, columns: list[str], note: str = "") -> None:
        for c in columns:
            m.append((dataset, file, c, family, how, when, note))

    # ---------------------------------------------------------------- Uganda
    d, f = "uganda_hiv_retesting", "aim3trial_final.csv"
    add(d, f, "lever", "design", "design", ["studygroup"], "1 = control, 2 = incentive, 3 = deposit")
    add(d, f, "taken up", "record", "after", ["BLdeposit", "Mo3deposit_total"])
    add(d, f, "taken up", "reported", "after", ["acceptdeposit", "willingtodeposit", "Mo3deposit3mo", "Mo6deposit6mo"])
    add(d, f, "cost", "record", "after", ["deposittoday", "refundtoday"], "no label in the file; the names suggest the amount deposited and the amount refunded on the day")
    add(d, f, "habit", "record", "after", ["Mo3retest", "Mo6retest", "Mo3Mo6retest"], "the rewarded action; also use of a preventive service (access)")
    add(d, f, "habit", "reported", "after", ["Mo3hivtestagain", "Mo3noincentive", "Mo3withinterest", "Mo3notdeposited",
                                             "Mo6hivtestagain", "Mo6noincentive", "Mo6withinterest", "Mo6notdeposited"],
        "the person's own view of what they would have done without the lever; useful only for inferring")
    add(d, f, "cost", "reported", "before", ["travelcost", "moneymade1week"], "no label in the file; the names suggest travel cost and money made in one week")
    add(d, f, "access", "reported", "before", ["costoftravel", "missingwork"], "no label in the file; listed among concerns about HIV testing")
    add(d, f, "habit", "reported", "before", ["smoke", "currentlysmoke", "nuwcigarettes", "consumealcohol", "numdrinks", "numhivtests", "hivtest_12month"],
        "starting habits; most have no label in the file")

    # ---------------------------------------------------------------- In It To Quit
    d, f = "in_it_to_quit", "I2Q_Tables_Data.csv"
    add(d, f, "lever", "design", "design", ["treatment", "any_treat"])
    add(d, f, "habit", "test", "after", ["urine_2m_pass", "urine_6m_pass"])
    add(d, f, "access", "record", "after", ["d_total_counsel", "d_total_RX"])
    add(d, f, "habit", "reported", "before", ["b_smk_quit_times", "b_cig20perday", "quit_more_year",
                                              "b_fager_test_low", "b_fager_test_lowmod", "b_fager_test_mod", "b_fager_test_high"])

    # ---------------------------------------------------------------- CARES
    d, f = "cares_philippines", "cares6m.combined4_preanalysis.csv"
    add(d, f, "lever", "design", "design", ["group3", "finalgroup", "treatment_dc", "treatment_nodc"],
        "group3: 0 = control, 1 = offered CARES, 2 = cue cards (the label set in the file is shifted by one; see the manifest)")
    add(d, f, "taken up", "record", "after", ["takeup", "takeup_cue", "realclient_droppedout"])
    add(d, f, "cost", "record", "after", ["balance", "balance_062607", "amountofsavings", "initianldeposit"], "money the person put at stake")
    add(d, f, "habit", "test", "after", ["passedtest", "tooktest", "realclient_passedtest", "cuescontr_passedtest", "pre_passedtest_urine"])
    add(d, f, "habit", "record", "after", ["found"], "whether the person was found for the follow-up test; a model must say how people not found are treated")
    add(d, f, "habit", "reported", "after", ["pre_smokeseveryday_selfreport1", "pre_smokeseveryday_both"])
    # cigarette_spending is in the file but empty in every training row (found 2026-11-19), so it is not listed.
    add(d, f, "habit", "reported", "before", ["perday", "everyday", "tried_quit", "want_quit", "so_addicted", "actuallyquit_6mos"],
        "actuallyquit_6mos is the person's own forecast of quitting")
    add(d, f, "habit", "record", "before", ["smellsmoke"], "interviewer's observation")
    f = "cares1yr_preanalysis.csv"
    add(d, f, "lever", "design", "design", ["group3"])
    add(d, f, "taken up", "record", "after", ["takeup"])
    add(d, f, "habit", "test", "after", ["passedtest_1yr", "tooktest_1yr"], "stored as text Y or N")
    add(d, f, "habit", "record", "after", ["found_1yr"], "stored as text Y or N")

    # ---------------------------------------------------------------- Illinois
    d = "illinois_wellness"
    y_after, y_before = ("2017", "2018"), ("2016",)
    f = "participation.csv"
    add(d, f, "lever", "design", "design", ["treat"])
    add(d, f, "taken up", "record", "after", ["screening2016_c", "hra_c_yr1", "hra_c_yr2", "activity_f_c_yr1", "activity_s_c_yr1", "activity_f_c_yr2", "activity_s_c_yr2"])
    add(d, f, "habit", "record", "after", ["screening2017_c", "screening2018_c"], "taking a health screening one and two years later")
    add(d, f, "feature", "design", "before", ["male", "age50", "age37_49", "white", "salaryQ1", "salaryQ2", "salaryQ3", "salaryQ4", "CS", "faculty", "AP"],
        "the variables the random assignment was balanced on")
    f = "biometrics.csv"
    add(d, f, "lever", "design", "design", ["treat", "Strata_biometrics"])
    for stem in ("bmi", "systolic", "diastolic", "glucose", "tc", "hdl", "ldl", "trg", "waist", "weight", "high_bmi", "high_bp", "high_chol", "high_gluc"):
        add(d, f, "health", "test", "after", _years(stem, y_after))
        add(d, f, "health", "test", "before", _years(stem, y_before))
    for stem in ("tobacco_none", "activity_any", "activity_more"):
        add(d, f, "habit", "reported", "after", _years(stem, y_after))
        add(d, f, "habit", "reported", "before", _years(stem, y_before))
    add(d, f, "health", "reported", "after", _years("anxiety_never", y_after))
    add(d, f, "health", "reported", "before", _years("anxiety_never", y_before))
    add(d, f, "access", "reported", "after", _years("has_pcp", y_after))
    add(d, f, "access", "reported", "before", _years("has_pcp", y_before))
    f = "claims.csv"
    add(d, f, "lever", "design", "design", ["treat", "Strata_claims"])
    add(d, f, "cost", "record", "after", ["spend_0816_0717", "spend_0816_0119", "spendHosp_0816_0717", "spendHosp_0816_0119", "spendOff_0816_0717", "spendOff_0816_0119",
                                          "spendRx_0816_0717", "spendRx_0816_0119", "nonzero_spend_0816_0717", "nonzero_spend_0816_0119"])
    add(d, f, "cost", "record", "before", ["spend_0715_0716", "spendHosp_0715_0716", "spendOff_0715_0716", "spendRx_0715_0716", "nonzero_spend_0715_0716"])
    add(d, f, "access", "record", "after", ["pcp_any_visits_0816_0717", "pcp_any_visits_0816_0718", "pcp_total_visits_0816_0717", "pcp_total_visits_0816_0718",
                                            "pos_office_outpatient_0816_0717", "pos_office_outpatient_0816_0718", "pos_er_critical_0816_0717", "pos_er_critical_0816_0718",
                                            "pos_hospital_0816_0717", "pos_hospital_0816_0718"])
    add(d, f, "access", "record", "before", ["pcp_any_visits_1015_0716", "pcp_total_visits_1015_0716", "pos_office_outpatient_1015_0716", "pos_er_critical_1015_0716", "pos_hospital_1015_0716"])
    add(d, f, "health", "record", "after", ["diabetes_0816_0717", "diabetes_0816_0718", "hypertension_0816_0717", "hypertension_0816_0718", "hyperlipidemia_0816_0717", "hyperlipidemia_0816_0718"],
        "a diagnosis written on an insurance claim")
    add(d, f, "health", "record", "before", ["diabetes_1015_0716", "hypertension_1015_0716", "hyperlipidemia_1015_0716"], "a diagnosis written on an insurance claim")
    add(d, f, "feature", "record", "after", ["covg_0816_0717", "covg_0816_0119"], "share of months with health coverage; the documentation uses it as a weight for spending")
    f = "firm_admin.csv"
    add(d, f, "lever", "design", "design", ["treat"])
    add(d, f, "habit", "record", "after", ["gym_0816_0717", "gym_0816_0119"])
    add(d, f, "habit", "record", "before", ["gym_0815_0716"])
    add(d, f, "work", "record", "after", ["sickleave_0816_0717", "sickleave_0816_0119", "terminated_0717", "terminated_0119", "promotion_0616_0717", "promotion_0616_0119"])
    add(d, f, "work", "record", "before", ["sickleave_0815_0716"])
    add(d, f, "work", "mixed", "after", ["prod_index_yr1", "prod_index_yr2"])
    add(d, f, "work", "mixed", "before", ["prod_index_yr0"])
    f = "marathon.csv"
    add(d, f, "lever", "design", "design", ["treat"])
    add(d, f, "habit", "record", "after", ["marathon_2017", "marathon_2018"])
    add(d, f, "habit", "record", "before", ["marathon_2014_2016"])
    f = "online_surveys.csv"
    s_after, s_before = ("0717", "0718"), ("0716",)
    add(d, f, "lever", "design", "design", ["treat"])
    for stem in ("cursmk", "othersmk", "formsmk", "drink", "drinkhvy", "active", "active_try"):
        add(d, f, "habit", "reported", "after", _years(stem, s_after))
        add(d, f, "habit", "reported", "before", _years(stem, s_before))
    for stem in ("health1", "health2", "chronic", "problems", "energy", "ehealth", "overweight", "badhealth", "sickdays"):
        add(d, f, "health", "reported", "after", _years(stem, s_after))
        add(d, f, "health", "reported", "before", _years(stem, s_before))
    for stem in ("physician", "hospital", "druguse", "everscreen"):
        add(d, f, "access", "reported", "after", _years(stem, s_after))
        add(d, f, "access", "reported", "before", _years(stem, s_before))
    for stem in ("productive", "presenteeism", "jobsatisf1", "happywork"):
        add(d, f, "work", "reported", "after", _years(stem, s_after))

    # ---------------------------------------------------------------- Oregon
    d = "oregon_health_insurance"
    f = "oregonhie_descriptive_vars.csv"
    add(d, f, "lever", "design", "design", ["treatment", "numhh_list", "draw_lottery"], "numhh_list: the chance of being drawn depends on it, so every comparison must account for it")
    add(d, f, "taken up", "record", "after", ["applied_app", "approved_app"])
    add(d, f, "health", "record", "after", ["postn_death"])
    add(d, f, "feature", "record", "before", ["birthyear_list", "female_list", "english_list", "self_list", "first_day_list", "have_phone_list", "pobox_list", "zip_msa_list"],
        "known from the lottery list, so the lottery cannot have changed them")
    f = "oregonhie_stateprograms_vars.csv"
    add(d, f, "taken up", "record", "after", ["ohp_all_ever_inperson", "ohp_all_ever_firstn_30sep2009", "ohp_all_mo_inperson", "ohp_all_mo_firstn_30sep2009",
                                              "ohp_all_end_inperson", "ohp_all_end_30sep2009", "ohp_all_at_12m", "ohp_all_mo_12m"],
        "whether and how long the person was actually covered by Medicaid")
    f = "oregonhie_inperson_vars.csv"
    add(d, f, "taken up", "reported", "after", ["ins_any_inp", "ins_ohp_inp", "ins_private_inp"])
    add(d, f, "health", "test", "after", ["bp_sar_inp", "bp_dar_inp", "chl_inp", "hdl_inp", "a1c_inp", "bmi_inp"])
    add(d, f, "health", "mixed", "after", ["cvd_risk_point_inp"], "Framingham score, calculated from measured and reported values")
    add(d, f, "health", "reported", "after", ["health_last12_inp", "health_change_inp", "sf4_inp", "phqtot_inp", "pcs8_score_inp", "mcs8_score_inp", "happiness_inp"])
    add(d, f, "health", "reported", "before", ["ast_dx_pre_lottery_inp", "dia_dx_pre_lottery_inp", "hbp_dx_pre_lottery_inp", "chl_dx_pre_lottery_inp", "ami_dx_pre_lottery_inp",
                                               "chf_dx_pre_lottery_inp", "emp_dx_pre_lottery_inp", "kid_dx_pre_lottery_inp", "cancer_dx_pre_lottery_inp", "dep_dx_pre_lottery_inp"],
        "asked at the visit about the time before the lottery")
    add(d, f, "habit", "reported", "after", ["smk_curr_inp"], "asked after the lottery, so coverage may have changed it")
    add(d, f, "cost", "reported", "after", ["tot_med_spend_other_inp", "any_oop_spending_inp", "owe_inp", "borrow_inp"])
    add(d, f, "cost", "mixed", "after", ["catastrophic_exp_inp"])
    add(d, f, "access", "reported", "after", ["usual_clinic_inp", "needmet_med_inp", "needmet_ment_inp", "needmet_rx_inp", "doc_any_incl_probe_inp", "doc_num_incl_probe_inp",
                                              "ed_any_incl_probe_inp", "ed_num_incl_probe_inp", "surg_any_incl_probe_inp", "surg_num_incl_probe_inp",
                                              "hosp_any_incl_probe_inp", "hosp_num_incl_probe_inp", "rx_any_mod_inp", "rx_num_mod_inp"])
    add(d, f, "quality", "reported", "after", ["med_qual_inp", "chl_chk_inp", "pap_chk_inp", "mam_chk_inp", "fobt_chk_inp", "col_chk_inp", "psa_chk_inp", "did_flu_inp"],
        "rated quality, and preventive checks received")
    add(d, f, "quality", "reported", "after", ["dia_dx_post_lottery_inp", "hbp_dx_post_lottery_inp", "chl_dx_post_lottery_inp", "dep_dx_post_lottery_inp"],
        "a disease found after the lottery: a sign that care detects disease")
    add(d, f, "quality", "record", "after", ["hbp_diure_med_inp", "antihyperlip_med_inp", "diabetes_med_inp", "antidep_med_inp"],
        "medicines recorded at the visit: a sign that a disease is being treated")
    add(d, f, "feature", "design", "after", ["weight_total_inp", "sample_resp_inp"], "survey weight, and whether the person responded")
    f = "oregonhie_survey12m_vars.csv"
    add(d, f, "taken up", "reported", "after", ["ins_any_12m", "ins_ohp_12m", "ins_months_12m"])
    add(d, f, "access", "reported", "after", ["usual_place_12m", "usual_clinic_12m", "usual_doc_12m", "need_med_12m", "needmet_med_12m", "needmet_rx_12m", "needmet_dent_12m",
                                              "reason_care_cost_12m", "reason_care_ins_12m", "reason_care_apt_12m", "reason_rx_cost_12m",
                                              "doc_any_12m", "doc_num_mod_12m", "er_any_12m", "er_num_mod_12m", "hosp_any_12m", "hosp_num_mod_12m", "rx_any_12m", "rx_num_mod_12m"])
    add(d, f, "quality", "reported", "after", ["med_qual_12m", "med_qual_bin_12m", "chl_chk_12m", "dia_chk_12m", "mam_chk_12m", "pap_chk_12m", "smk_quit_12m", "er_noner_12m",
                                               "dia_rx_12m", "hbp_rx_12m", "chl_rx_12m", "dep_rx_12m", "ast_rx_12m"])
    add(d, f, "cost", "reported", "after", ["cost_any_oop_12m", "cost_tot_oop_12m", "cost_doc_oop_12m", "cost_er_oop_12m", "cost_rx_oop_12m", "cost_oth_oop_12m",
                                            "cost_any_owe_12m", "cost_tot_owe_12m", "cost_borrow_12m", "cost_refused_12m"])
    add(d, f, "health", "reported", "after", ["health_gen_12m", "health_gen_bin_12m", "health_chg_12m", "baddays_phys_12m", "baddays_ment_12m", "baddays_tot_12m",
                                              "health_work_12m", "dep_interest_12m", "dep_sad_12m", "happiness_12m"])
    add(d, f, "habit", "reported", "after", ["smk_ever_12m", "smk_curr_12m", "smk_avg_mod_12m", "physical_act_12m"])
    add(d, f, "feature", "design", "after", ["weight_12m", "sample_12m_resp"], "survey weight, and whether the person responded")
    f = "oregonhie_ed_vars.csv"
    add(d, f, "access", "record", "after", ["any_visit_ed", "num_visit_cens_ed", "any_hosp_ed", "num_hosp_cens_ed", "any_out_ed", "num_out_cens_ed"])
    add(d, f, "access", "record", "before", ["any_visit_pre_ed", "num_visit_pre_cens_ed", "any_hosp_pre_ed", "num_hosp_pre_cens_ed"])
    add(d, f, "quality", "record", "after", ["num_ne_ed", "num_epct_ed", "num_edcnpa_ed", "num_edcnnp_ed", "any_acsc_ed", "any_chron_ed"],
        "emergency visits sorted by whether earlier or ordinary care could have dealt with them")
    add(d, f, "quality", "record", "before", ["num_ne_pre_ed", "num_epct_pre_ed", "num_edcnpa_pre_ed", "num_edcnnp_pre_ed", "any_acsc_pre_ed", "any_chron_pre_ed"])
    add(d, f, "cost", "record", "after", ["charg_tot_ed", "ed_charg_tot_ed"], "charges billed by hospitals, not what was paid")
    add(d, f, "cost", "record", "before", ["charg_tot_pre_ed", "ed_charg_tot_pre_ed"], "charges billed by hospitals, not what was paid")
    add(d, f, "feature", "design", "design", ["sample_ed"], "only people in the postal areas of the emergency-department study")

    # ---------------------------------------------------------------- Kenya
    d = "kenya_malaria_subsidy"
    f = "ACT_AllMain_FINAL_pub.csv"
    add(d, f, "lever", "design", "design", ["coartemprice", "rdt_any", "rdt_free", "rdt_15", "rdt_15r", "ex_post", "totstrata"])
    add(d, f, "access", "record", "after", ["sought_treat", "used_act", "used_rdt", "num_actv", "used_act_adult", "used_act_teen", "used_act_kid", "used_act_baby"],
        "from shop logs: what the household did with its vouchers")
    add(d, f, "quality", "test", "after", ["rdt_pos"], "whether the person treated really had malaria: the measure of whether the drug reaches the right people")
    add(d, f, "quality", "mixed", "after", ["LOG_mal_prob21"], "a malaria chance predicted by the study team from symptoms")
    add(d, f, "health", "reported", "after", ["E_tabJ_illness"])
    add(d, f, "health", "reported", "before", ["B_mal_episode", "B_mal_ct"])
    add(d, f, "cost", "reported", "before", ["B_antimal_cost"])
    add(d, f, "access", "reported", "before", ["base_mtest", "B_heard_act", "B_dist_km", "dist_clinic"], "B_dist_km and dist_clinic are distances, measured by the study")
    f = "ACT_IllLvlMainWithMalProbs_FINAL_pub.csv"
    add(d, f, "lever", "design", "design", ["coartemprice", "rdt_any"])
    # sought_treat is in this file but empty in every training row (found 2026-11-19), so it is not listed here; the household file has it.
    add(d, f, "access", "reported", "after", ["care_chem", "care_hc", "care_nothing", "took_maltest", "took_rdt", "took_micro", "took_act", "took_antimal",
                                              "took_act_hc", "took_act_chem"], "one row per illness episode reported at the end")
    add(d, f, "access", "record", "after", ["used_act_v"])
    add(d, f, "quality", "reported", "after", ["took_antibio", "took_subst"])
    add(d, f, "quality", "test", "after", ["used_act_pos"])
    add(d, f, "quality", "mixed", "after", ["mal_prob"])
    f = "ACT_PharmLogPos_FINAL_pub.csv"
    add(d, f, "access", "record", "after", ["used_act", "used_rdt"], "one row per shop visit with a voucher")
    add(d, f, "quality", "test", "after", ["rdt_pos"])
    f = "ACT_NonProjectTxns_FINAL_pub.csv"
    add(d, f, "cost", "record", "after", ["price_antimal", "c3c_med1_total_cost"], "other malaria drugs bought at shops; no household number in this file")
    add(d, f, "quality", "record", "after", ["c3d_med1_full_dose"], "whether a full dose was bought")
    f = "ACT_BaselineMal_FINAL_pub.csv"
    add(d, f, "access", "reported", "before", ["took_act", "no_antimal", "drugs_public", "drugs_chemist"])
    add(d, f, "cost", "reported", "before", ["antimal_cost"])

    # ---------------------------------------------------------------- RAND
    d, f = "rand_hie_extract", "RandHIE.csv"
    add(d, f, "lever", "design", "design", ["plan", "coins", "idp", "mdeoff", "pioff"],
        "plan number; coinsurance rate; individual deductible plan; maximum expenditure offer; participation incentive payment")
    add(d, f, "cost", "record", "after", ["meddol", "outpdol", "drugdol", "suppdol", "mentdol", "inpdol", "binexp"],
        "covered expenses: all medical, outpatient, drugs, supplies, psychotherapy, inpatient; binexp = 1 if any medical expense")
    add(d, f, "access", "record", "after", ["mdvis", "notmdvis", "mentvis", "totadm"], "visits to physicians, to other providers, psychotherapy visits, hospital admissions, per year")
    add(d, f, "health", "reported", "unknown", ["ghindx", "mhi", "disea", "physlm", "hlthg", "hlthf", "hlthp"],
        "general health index, mental health index, number of chronic diseases, physical limitation, self-rated health; "
        "one value per person, the same in every study year (checked in the output); the documentation does not say when it was taken")
    add(d, f, "feature", "record", "before", ["xage", "female", "black", "income", "educdec", "num", "site", "year", "tookphys"],
        "age, sex, race of household head, family income, education of household head, family size, site, study year, took the baseline physical")

    # ---------------------------------------------------------------- NHANES
    d = "nhanes_2017_2018"
    add(d, "COT_J.csv", "habit", "test", "after", ["LBXCOT", "LBXHCT"], "nicotine markers in blood; 'after' has no meaning here because there is no lever")
    add(d, "NHANES_2017_2018_MORT_2019_PUBLIC.dat", "health", "record", "after", ["mortstat", "ucod_leading", "permth_exm", "permth_int", "diabetes", "hyperten"],
        "alive or dead, leading cause, months of follow-up, diabetes or high blood pressure named on the death record")
    add(d, "BIOPRO_J.csv", "health", "test", "after", ["LBXSATSI", "LBXSASSI", "LBXSGTSI", "LBXSAPSI", "LBXSGL", "LBXSCH", "LBXSTR", "LBXSCR", "LBXSBU", "LBXSUA", "LBXSAL", "LBXSTB"])
    add(d, "DEMO_J.csv", "feature", "record", "before", ["RIDAGEYR", "RIAGENDR", "RIDRETH3", "DMDEDUC2", "INDFMPIR", "WTMEC2YR", "SDMVPSU", "SDMVSTRA"])

    if len(m) > MAX_MEASURES:
        raise ValueError(f"the list has {len(m)} measures, above MAX_MEASURES={MAX_MEASURES}")
    return m


# What can be calculated directly from groups formed by chance, and what can only be inferred with more assumptions.
# Written by the AI on 2026-11-19. No number of any outcome was computed to write these lines.
CALCULATIONS: dict[str, dict[str, tuple[str, ...]]] = {
    "uganda_hiv_retesting": {
        "direct": (
            "The chance of retesting in the incentive group minus the chance in the control group, and the same for the deposit group: the effect of offering each lever.",
            "Incentive group against deposit group: a reward against a self-chosen penalty, in one trial and one population.",
            "People who must be offered the lever for one more retester = 1 / difference in chances.",
            "Reward money per extra retester: the reward is US$7 per retest, from the design.",
        ),
        "infer": (
            "The effect of actually making a deposit: the offer was random, the choice to deposit was not.",
            "Any effect on HIV infection or on health: the file has the retesting action, not a health result.",
        ),
    },
    "in_it_to_quit": {
        "direct": (
            "The chance of passing the urine test at 2 and at 6 months in each incentive group minus the chance under usual care.",
            "The two commitment groups against Rewards Only: what the deposit option adds on top of a reward.",
            "Counselling sessions attended and prescriptions given, by group: use of quitting support (access).",
        ),
        "infer": (
            "The effect of a penalty on its own: every group other than usual care also received rewards.",
            "Cost per extra quitter: the incentive amounts are not in the file.",
        ),
    },
    "cares_philippines": {
        "direct": (
            "The chance of passing the urine test at 6 and at 12 months among those offered CARES minus the chance in the control group: the effect of offering a self-chosen penalty.",
            "The same for cue cards.",
            "The share who sign the contract when it is offered.",
        ),
        "infer": (
            "The effect on those who signed = effect of the offer / share who signed. This needs the assumption that the offer changes nothing for people who decline.",
            "People not found at follow-up have no test result. Counting them as still smoking, or leaving them out, are two different assumptions with two different answers.",
        ),
    },
    "illinois_wellness": {
        "direct": (
            "Average monthly medical spending, eligible group minus control, after one year and after 30 months (cost).",
            "Measured blood pressure, cholesterol, glucose and body mass index one and two years later, eligible minus control (health).",
            "Taking a screening in later years, gym visits and marathon entries from records, reported smoking and drinking (habits).",
            "Primary-care visits, emergency and hospital days from claims, and having a primary physician (access).",
        ),
        "infer": (
            "The effect of taking part, not just of being eligible = effect of eligibility / share who took part, with the same kind of assumption as for CARES.",
            "Which reward size works: the amounts were assigned by chance in the study but are not in the public files.",
            "Anything that joins two files, for example the spending of people with high blood pressure: the files cannot be linked.",
        ),
    },
    "oregon_health_insurance": {
        "direct": (
            "For every measure: people drawn minus people not drawn, compared within the same household size on the list. This is the effect of winning the chance to apply.",
            "Measured health, cost to the person, access and quality are all recorded for one population.",
        ),
        "infer": (
            "The effect of being covered = effect of winning / difference in the share covered between winners and the others. This needs the assumption that winning matters only through coverage.",
            "Whether the effect differs for smokers: smoking was asked after the lottery, so coverage may have changed who counts as a smoker.",
            "What excluding a group from coverage would do: the reverse of giving coverage, assumed to be symmetric.",
            "Cost to the payer: the files have hospital charges and the person's own spending, not what Medicaid paid.",
        ),
    },
    "kenya_malaria_subsidy": {
        "direct": (
            "The chance that a household uses the drug voucher at each price: how use falls as the price rises (access).",
            "Among people who take the drug, the share who test positive, at each price: whether a higher price screens out people who do not need the drug (quality of targeting).",
            "The effect of a test voucher on both.",
            "Subsidy money per extra treated case: the subsidy is the unsubsidised price minus the assigned price.",
        ),
        "infer": (
            "Health results of being treated or not: the files have reports of illness, not of recovery.",
            "Anything about habits: none is recorded.",
        ),
    },
    "rand_hie_extract": {
        "direct": (
            "Average yearly spending by type, and visits and hospital admissions, at each coinsurance rate (cost, access).",
            "The chance of any medical spending in a year at each rate.",
        ),
        "infer": (
            "Effects on health: only if the health measures were taken after the plans started (see the check in the output).",
            "Anything about habits: none is recorded in this extract.",
        ),
    },
    "nhanes_2017_2018": {
        "direct": (),
        "infer": (
            "How the chance of death within about three years differs with the cotinine level, for people of the same age and sex. This is an association: smokers differ from non-smokers in other ways too.",
        ),
    },
}


# Columns whose count of filled cells is not shown. For these, the count is in effect an outcome count:
# the cell is filled only for people who did something (came back, opened an account, took a test), and either
# only one study group can have a value, or being filled is the main outcome itself. The script computes the
# count (it has to, to know the column is not empty) and writes "withheld" in place of the number.
# The student can ask for the numbers; until then they stay out of the documents (working rule: guess before looking).
_UG, _CA = ("uganda_hiv_retesting", "aim3trial_final.csv"), ("cares_philippines", "cares6m.combined4_preanalysis.csv")
WITHHOLD: dict[tuple[str, str, str], str] = {
    **{(*_UG, c): "filled only for people who came back at that visit, so the count is the number who retested" for c in ("Mo3hivtestagain", "Mo6hivtestagain")},
    **{(*_UG, c): "asked in one study group, of people who came back, so the count is an outcome count for that group"
       for c in ("Mo3noincentive", "Mo6noincentive", "Mo3withinterest", "Mo6withinterest", "Mo3notdeposited", "Mo6notdeposited", "Mo3deposit3mo", "Mo6deposit6mo")},
    **{(*_UG, c): "filled only for people who made a deposit, which only the deposit group could do" for c in ("deposittoday", "refundtoday")},
    **{(*_CA, c): "filled only for people who opened a CARES account, which only the group offered CARES could do"
       for c in ("balance", "balance_062607", "amountofsavings", "initianldeposit", "realclient_droppedout")},
    ("kenya_malaria_subsidy", "ACT_AllMain_FINAL_pub.csv", "rdt_pos"): "filled only for households that used a test voucher, which only the voucher groups could do",
    ("kenya_malaria_subsidy", "ACT_PharmLogPos_FINAL_pub.csv", "rdt_pos"): "filled only for shop visits where a test voucher was used",
    ("kenya_malaria_subsidy", "ACT_IllLvlMainWithMalProbs_FINAL_pub.csv", "used_act_pos"): "filled only for the group sampled for a test after treatment",
}
