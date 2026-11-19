# Oregon Health Insurance Experiment: column list of the training copies

Made by `make_oregon_column_list.py` from the schema files, the build record and the training copies. No test copy was read.
"Present" is the number of training rows with a value in the column; an empty cell is a missing value.
Corrected on 2026-11-19: in the first version, empty cells of the 12 text columns (return mode and language of the three mail surveys; party and status codes of the voting file) were counted as present. The numbers of all other columns are unchanged.

| File | Training rows | Test rows (locked) | Columns |
|---|---|---|---|
| `oregonhie_descriptive_vars.csv` | 59,937 | 14,985 | 22 |
| `oregonhie_stateprograms_vars.csv` | 59,937 | 14,985 | 36 |
| `oregonhie_survey0m_vars.csv` | 59,937 | 14,985 | 123 |
| `oregonhie_survey6m_vars.csv` | 59,937 | 14,985 | 133 |
| `oregonhie_survey12m_vars.csv` | 59,937 | 14,985 | 150 |
| `oregonhie_inperson_vars.csv` | 16,466 | 4,279 | 89 |
| `oregonhie_ed_vars.csv` | 19,675 | 4,971 | 88 |
| `oregonhie_patterns_vars.csv` | 19,675 | 4,971 | 35 |
| `oregon_voting_vars.csv` | 59,937 | 14,985 | 135 |

## `oregonhie_descriptive_vars.csv`

Source file: `oregon_puf/OHIE_Public_Use_Files/OHIE_Data/oregonhie_descriptive_vars.dta`. Training rows: 59,937.

| # | Column | Stored type | Present | Label in the file | Codes |
|---|---|---|---|---|---|
| 1 | `person_id` | float32 | 59,937 | Scrambled individual identifier |  |
| 2 | `household_id` | float32 | 59,937 | Scrambled household identifier |  |
| 3 | `treatment` | int8 | 59,937 | Selected in the lottery | 0 = Not selected; 1 = Selected |
| 4 | `draw_treat` | float64 | 23,867 | Lottery draw for those selected in lottery: provided by state government | 1 = Draw 1: selected in lottery 03/05/2008; 2 = Draw 2: selected in lottery 03/27/2008; 3 = Draw 3: selected in lottery 04/08/2008; 4 = Draw 4: selected in lottery 05/01/2008; 5 = Draw 5: selected in lottery 06/02/2008; 6 = Draw 6: selected in lottery 07/01/2008; 7 = Draw 7: selected in lottery 08/01/2008; 8 = Draw 8: selected in lottery 09/02/2008 |
| 5 | `draw_lottery` | int8 | 59,937 | Lottery draw for those selected, 'matched' draw for those not (see User Guide) | 1 = Lottery Draw 1; 2 = Lottery Draw 2; 3 = Lottery Draw 3; 4 = Lottery Draw 4; 5 = Lottery Draw 5; 6 = Lottery Draw 6; 7 = Lottery Draw 7; 8 = Lottery Draw 8 |
| 6 | `applied_app` | float64 | 23,837 | Submitted an application to OHP | 1 = Submitted an Application to OHP; 0 = Did NOT submit an application to OHP |
| 7 | `approved_app` | float64 | 23,837 | Application approved | 0 = No; 1 = Yes |
| 8 | `dt_notify_lottery` | int16 | 59,937 | Lottery draw date for treatment and matched controls | 17601 = 10mar2008; 17629 = 07apr2008; 17638 = 16apr2008; 17661 = 09may2008; 17694 = 11jun2008; 17727 = 14jul2008; 17756 = 12aug2008; 17786 = 11sep2008 |
| 9 | `dt_retro_coverage` | float32 | 59,937 | Date insurance coverage begins, applied retroactively after application approval |  |
| 10 | `dt_app_decision` | float64 | 14,536 | Date of application decision |  |
| 11 | `postn_death` | int8 | 59,937 | Death post notification date (2008 and 2009): Oregon Vital Statistics data | 0 = Alive; 1 = Dead |
| 12 | `numhh_list` | int8 | 59,937 | Number of people in household on lottery list | 1 = signed self up; 2 = signed self up + 1 additional person; 3 = signed self up + 2 additional people |
| 13 | `birthyear_list` | int16 | 59,937 | Birth year: lottery list data |  |
| 14 | `have_phone_list` | int8 | 59,937 | Gave a phone number on lottery sign up: lottery list data | 0 = Did NOT give phone number; 1 = Gave Phone Number |
| 15 | `english_list` | int8 | 59,937 | Individual requested english-language materials: lottery list data | 1 = Requested English materials; 0 = Requested materials in language other than english |
| 16 | `female_list` | float64 | 59,937 | Female: lottery list data | 0 = 0: Male; 1 = 1: Female |
| 17 | `first_day_list` | int8 | 59,937 | Signed up for lottery list on first day: lottery list data | 0 = Did NOT sign up for lottery list on first day; 1 = Signed up for lottery list on first day |
| 18 | `last_day_list` | int8 | 59,937 | Signed up for lottery list on last day: lottery list data | 0 = Did NOT sign up for lottery list on last day; 1 = Signed up for lottery list on last day |
| 19 | `pobox_list` | int8 | 59,937 | Gave a PO Box as an address: lottery list data | 0 = 0: Not POBOX; 1 = 1: POBOX |
| 20 | `self_list` | int8 | 59,937 | Individual signed him or herself up for the lottery list | 1 = Signed self up; 0 = Did NOT sign self up |
| 21 | `week_list` | int8 | 59,937 | Week of lottery sign up: lottery list data | 1 = Week 1; 2 = Week 2; 3 = Week 3; 4 = Week 4; 5 = Week 5; 6 = Week 6 |
| 22 | `zip_msa_list` | float64 | 59,936 | Zip code from lottery list is a metropolitan statistical area | 0 = Zip code of residence NOT in a MSA; 1 = Zip code of residence in a MSA |

## `oregonhie_stateprograms_vars.csv`

Source file: `oregon_puf/OHIE_Public_Use_Files/OHIE_Data/oregonhie_stateprograms_vars.dta`. Training rows: 59,937.

| # | Column | Stored type | Present | Label in the file | Codes |
|---|---|---|---|---|---|
| 1 | `person_id` | float32 | 59,937 | Scrambled individual identifier |  |
| 2 | `ohp_all_ever_matchn_30sep2009` | int8 | 59,937 | Ever enrolled in Medicaid from matched notification date to 30sep2009 | 0 = NOT enrolled; 1 = Enrolled |
| 3 | `ohp_all_ever_firstn_survey0m` | float64 | 46,684 | Ever enrolled in Medicaid from first notification date (10mar2008) to 30aug2008 | 0 = NOT enrolled; 1 = Enrolled |
| 4 | `ohp_all_ever_firstn_survey6m` | float64 | 10,392 | Ever enrolled in Medicaid from first notification date (10mar2008) to 28feb2009 | 0 = NOT enrolled; 1 = Enrolled |
| 5 | `ohp_all_ever_inperson` | float64 | 16,466 | Ever enrolled in Medicaid from 10mar2008 until in-person interview date | 0 = NOT enrolled; 1 = Enrolled |
| 6 | `ohp_all_ever_firstn_30sep2009` | int8 | 59,937 | Ever enrolled in Medicaid from 1st not. date (10mar2008) to 30sep2009 | 0 = NOT enrolled; 1 = Enrolled |
| 7 | `ohp_all_end_30sep2009` | int8 | 59,937 | Enrolled in Medicaid on 30sep2009 | 0 = NOT enrolled; 1 = Enrolled |
| 8 | `ohp_all_end_survey0m` | float64 | 46,684 | Enrolled in Medicaid on 30aug2008 | 0 = NOT enrolled; 1 = Enrolled |
| 9 | `ohp_all_end_survey6m` | float64 | 10,392 | Enrolled in Medicaid on 28feb2009 | 0 = NOT enrolled; 1 = Enrolled |
| 10 | `ohp_all_end_inperson` | float64 | 16,466 | Enrolled in Medicaid on in-person interview date | 0 = NOT enrolled; 1 = Enrolled |
| 11 | `ohp_all_at_12m` | float64 | 46,684 | Enrolled in Medicaid at 12m survey return | 0 = NOT enrolled; 1 = Enrolled |
| 12 | `ohp_all_mo_matchn_30sep2009` | int8 | 59,937 | Number of months on Medicaid from matched notification date to 30sep2009 | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months; 7 = 7 months; 8 = 8 months; 9 = 9 months; 10 = 10 months; 11 = 11 months; ... (20 codes in all) |
| 13 | `ohp_all_mo_firstn_survey0m` | float64 | 46,684 | Num. of months on Medicaid from first notification date (10mar2008) to 30aug2008 | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months |
| 14 | `ohp_all_mo_firstn_survey6m` | float64 | 10,392 | Num. of months on Medicaid from first notification date (10mar2008) to 28feb2009 | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months; 7 = 7 months; 8 = 8 months; 9 = 9 months; 10 = 10 months; 11 = 11 months; ... (13 codes in all) |
| 15 | `ohp_all_mo_inperson` | float64 | 16,466 | Number of months on Medicaid from 10mar2008 until in-person interview date | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months; 7 = 7 months; 8 = 8 months; 9 = 9 months; 10 = 10 months; 11 = 11 months; ... (32 codes in all) |
| 16 | `ohp_all_mo_firstn_30sep2009` | int8 | 59,937 | Num. of months on Medicaid from 1st not. date (10mar2008) to 30sep2009 | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months; 7 = 7 months; 8 = 8 months; 9 = 9 months; 10 = 10 months; 11 = 11 months; ... (20 codes in all) |
| 17 | `ohp_all_mo_12m` | float64 | 46,684 | Number of month on Medicaid during 6 months prior to 12m survey return | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months |
| 18 | `ohp_std_ever_matchn_30sep2009` | int8 | 59,937 | Ever enrolled in OHP Standard from matched notification date to 30sep2009 | 0 = NOT enrolled; 1 = Enrolled |
| 19 | `ohp_std_ever_inperson` | float64 | 16,466 | Ever enrolled in OHP Standard from 10mar2008 until in-person interview date | 0 = NOT enrolled; 1 = Enrolled |
| 20 | `ohp_std_ever_firstn_30sep2009` | int8 | 59,937 | Ever enrolled in OHP Standard from 1st not. date (10mar2008) to 30sep2009 | 0 = NOT enrolled; 1 = Enrolled |
| 21 | `snap_ever_prenotify07` | int8 | 59,937 | Ever personally on SNAP between 01jan2007 and matched notification date | 0 = No; 1 = Yes |
| 22 | `snap_ever_presurvey12m` | float64 | 46,684 | Ever personally on SNAP between 01jan2007 and 10mar2008 if in 12m sample | 0 = No; 1 = Yes |
| 23 | `snap_ever_matchn_30sep2009` | int8 | 59,937 | Ever personally on SNAP between matched notification date and 30sep2009 | 0 = No; 1 = Yes |
| 24 | `snap_ever_firstn_survey12m` | float64 | 46,684 | Ever personally on SNAP between 10mar2008 and 30sep2009 | 0 = No; 1 = Yes |
| 25 | `snap_tot_hh_prenotify07` | int16 | 59,937 | Total household benefits from SNAP case between 01jan2007 and matched notificati |  |
| 26 | `snap_tot_hh_presurvey12m` | float64 | 46,684 | Total household benefits from SNAP btween 1jan2007 and 10mar2008 if in 12m sampl |  |
| 27 | `snap_tot_hh_30sep2009` | int16 | 59,937 | Total household benefits from SNAP btween notification date and 30sep2009 |  |
| 28 | `snap_tot_hh_firstn_survey12m` | float64 | 46,684 | Total household benefits from SNAP btween 1st not date (10mar2008) and 30sep2009 |  |
| 29 | `tanf_ever_prenotify07` | int8 | 59,937 | Ever personally on TANF between 01jan2007 and matched notification date | 0 = No; 1 = Yes |
| 30 | `tanf_ever_presurvey12m` | float64 | 46,684 | Ever personally on TANF between 01jan2007 and 10mar2008 if in 12m sample | 0 = No; 1 = Yes |
| 31 | `tanf_ever_matchn_30sep2009` | int8 | 59,937 | Ever personally on TANF between notification date and 30sep2009 | 0 = No; 1 = Yes |
| 32 | `tanf_ever_firstn_survey12m` | float64 | 46,684 | Ever personally on TANF between 10mar2008 and 30sep2009 | 0 = No; 1 = Yes |
| 33 | `tanf_tot_hh_prenotify07` | float64 | 59,937 | Total household benefits from TANF case between 01jan2007 and matched notificati |  |
| 34 | `tanf_tot_hh_presurvey12m` | float64 | 46,684 | Total household benefits from TANF btween 1jan2007 and 10mar2008 if in 12m sampl |  |
| 35 | `tanf_tot_hh_30sep2009` | float64 | 59,937 | Total household benefits from TANF btween notification date and 30sep2009 |  |
| 36 | `tanf_tot_hh_firstn_survey12m` | float64 | 46,684 | Total household benefits from TANF btween 1st not date (10mar2008) and 30sep2009 |  |

## `oregonhie_survey0m_vars.csv`

Source file: `oregon_puf/OHIE_Public_Use_Files/OHIE_Data/oregonhie_survey0m_vars.dta`. Training rows: 59,937.

| # | Column | Stored type | Present | Label in the file | Codes |
|---|---|---|---|---|---|
| 1 | `person_id` | float32 | 59,937 | Scrambled individual identifier |  |
| 2 | `sample_0m` | int8 | 59,937 | Initial mail survey sample (individual was mailed an initial survey) | 0 = NOT in 0m mail survey sample; 1 = In 0m mail survey sample |
| 3 | `wave_survey0m` | float64 | 47,002 | Survey mailing wave for 0m survey | 1 = Survey Draw 1; 2 = Survey Draw 2; 3 = Survey Draw 3; 4 = Survey Draw 4; 5 = Survey Draw 5; 6 = Survey Draw 6; 7 = Survey Draw 7; 8 = Survey Draw 8 |
| 4 | `dt_mail_0m` | float64 | 46,684 | Date of first survey mailing 0m |  |
| 5 | `returned_0m` | float64 | 46,683 | Returned survey -- 0m | 0 = No; 1 = Yes |
| 6 | `dt_returned_0m` | float32 | 21,109 | Survey return date -- 0m |  |
| 7 | `ret_mode_0m` | str | 21,109 | Method of survey return -- 0m |  |
| 8 | `surv_lang_0m` | str | 21,109 | Survey language -- 0m |  |
| 9 | `in_survey_0m` | float64 | 46,684 | Has 0m survey data | 0 = No; 1 = Yes |
| 10 | `app_received_0m` | float64 | 20,717 | Received OHP application (as of survey response) | 0 = No; 1 = Yes |
| 11 | `app_sentin_0m` | float64 | 8,423 | Sent in OHP application (as of survey response) | 0 = No; 1 = Yes |
| 12 | `app_prob_inc_0m` | float64 | 2,396 | Didn't return OHP application: income/assets too high | 0 = No; 1 = Yes |
| 13 | `app_prob_ins_0m` | float64 | 2,396 | Didn't return OHP application: found other insurance | 0 = No; 1 = Yes |
| 14 | `app_prob_fin_0m` | float64 | 2,396 | Didn't return OHP application: haven't finished | 0 = No; 1 = Yes |
| 15 | `app_prob_not_0m` | float64 | 2,396 | Didn't return OHP application: decided not to apply | 0 = No; 1 = Yes |
| 16 | `app_prob_hass_0m` | float64 | 2,396 | Didn't return OHP application: paperwork was a hassle | 0 = No; 1 = Yes |
| 17 | `app_prob_find_0m` | float64 | 2,396 | Didn't return OHP application: couldn't find citizenship paperwork | 0 = No; 1 = Yes |
| 18 | `app_prob_ofind_0m` | float64 | 2,396 | Didn't return OHP application: couldn't find other paperwork | 0 = No; 1 = Yes |
| 19 | `app_prob_some_0m` | float64 | 2,396 | Didn't return OHP application: some other reason | 0 = No; 1 = Yes |
| 20 | `app_prob_dont_0m` | float64 | 2,396 | Didn't return OHP application: don't know why | 0 = No; 1 = Yes |
| 21 | `app_approved_det_0m` | float64 | 6,080 | Accepted to OHP standard | 1 = Yes; 2 = No; 3 = App pending |
| 22 | `app_deny_high_0m` | float64 | 6,027 | OHP Application denied: income/assets too high | 0 = No; 1 = Yes |
| 23 | `app_deny_long_0m` | float64 | 6,027 | OHP Application denied: not uninsured long enough | 0 = No; 1 = Yes |
| 24 | `app_deny_late_0m` | float64 | 6,027 | OHP Application denied: late return | 0 = No; 1 = Yes |
| 25 | `app_deny_pap_0m` | float64 | 6,027 | OHP Application denied: did not send citizenship paperwork | 0 = No; 1 = Yes |
| 26 | `app_deny_opap_0m` | float64 | 6,027 | OHP Application denied: did not send other required paperwork | 0 = No; 1 = Yes |
| 27 | `app_deny_oth_0m` | float64 | 6,027 | OHP Application denied: some other reason | 0 = No; 1 = Yes |
| 28 | `app_deny_dont_0m` | float64 | 6,027 | OHP Application denied: don't know why | 0 = No; 1 = Yes |
| 29 | `ins_ohp_0m` | float64 | 18,391 | Currently have OHP insurance | 0 = No; 1 = Yes |
| 30 | `ins_medicare_0m` | float64 | 21,109 | Currently have Medicare | 0 = No; 1 = Yes |
| 31 | `ins_employer_0m` | float64 | 21,109 | Currently have employer health plan | 0 = No; 1 = Yes |
| 32 | `ins_privpay_0m` | float64 | 21,109 | Currently have private insurance | 0 = No; 1 = Yes |
| 33 | `ins_othcov_0m` | float64 | 21,109 | Currently have other insurance coverage | 0 = No; 1 = Yes |
| 34 | `ins_noins_0m` | float64 | 21,109 | Currently have no insurance | 0 = No; 1 = Yes |
| 35 | `ins_months_0m` | float64 | 20,782 | For how many of the last 6 months did you have insurance? | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months |
| 36 | `usual_place_0m` | float64 | 20,800 | Have usual place of care | 0 = No; 1 = Yes |
| 37 | `usual_care_0m` | float64 | 13,181 | Usual place for medical care | 1 = private clinic; 2 = public clinic; 3 = hospital-based clinic; 4 = hospital ER; 5 = urgent care clinic; 6 = other place; 7 = don't have usual place |
| 38 | `usual_clinic_0m` | float64 | 19,782 | Usual place of care is clinic, non urgent-care | 0 = No; 1 = Yes |
| 39 | `need_med_0m` | float64 | 20,941 | Needed medical care in the last six months | 0 = No; 1 = Yes |
| 40 | `needmet_qn_med_0m` | float64 | 15,935 | Got all needed medical care, last six months, original question | 1 = Yes; 2 = No; 3 = I didn't need care |
| 41 | `needmet_med_0m` | float64 | 20,170 | Got all needed medical care in last 6 months, or no med. care needed (original v | 0 = No; 1 = Yes |
| 42 | `reason_care_cost_0m` | float64 | 9,663 | Went without care (most recent): cost too much | 0 = No; 1 = Yes |
| 43 | `reason_care_ins_0m` | float64 | 9,663 | Went without care (most recent): no insurance | 0 = No; 1 = Yes |
| 44 | `reason_care_doc_0m` | float64 | 9,663 | Went without care (most recent): doc wouldn't take insurance | 0 = No; 1 = Yes |
| 45 | `reason_care_owe_0m` | float64 | 9,663 | Went without care (most recent): owed money to provider | 0 = No; 1 = Yes |
| 46 | `reason_care_apt_0m` | float64 | 9,663 | Went without care (most recent): couldn't get an appointment | 0 = No; 1 = Yes |
| 47 | `reason_care_closed_0m` | float64 | 9,663 | Went without care (most recent): office wasn't open | 0 = No; 1 = Yes |
| 48 | `reason_care_nodoc_0m` | float64 | 9,663 | Went without care (most recent): didn't have a doctor | 0 = No; 1 = Yes |
| 49 | `reason_care_other_0m` | float64 | 9,663 | Went without care (most recent): Other | 0 = No; 1 = Yes |
| 50 | `reason_care_dont_0m` | float64 | 9,663 | Went without care (most recent): don't know | 0 = No; 1 = Yes |
| 51 | `need_rx_0m` | float64 | 20,937 | Needed prescription medications in the last six months | 0 = No; 1 = Yes |
| 52 | `needmet_qn_rx_0m` | float64 | 14,884 | Got all needed prescriptions, last six months, original question | 1 = Yes; 2 = No; 3 = I didn't need care |
| 53 | `needmet_rx_0m` | float64 | 20,435 | Got all needed prescriptions in last six months, if prescriptions needed | 0 = No; 1 = Yes |
| 54 | `reason_rx_cost_0m` | float64 | 6,943 | Went without prescription medication (most recent): cost too much | 0 = No; 1 = Yes |
| 55 | `reason_rx_ins_0m` | float64 | 6,943 | Went without prescription medication (most recent): no insurance | 0 = No; 1 = Yes |
| 56 | `reason_rx_doc_0m` | float64 | 6,943 | Went without prescription medication (most recent): didn't have doctor | 0 = No; 1 = Yes |
| 57 | `reason_rx_get_0m` | float64 | 6,943 | Went without prescription medication (most recent): couldn't get prescription | 0 = No; 1 = Yes |
| 58 | `reason_rx_pharm_0m` | float64 | 6,943 | Went without prescription medication (most recent): couldn't get to pharmacy | 0 = No; 1 = Yes |
| 59 | `reason_rx_other_0m` | float64 | 6,943 | Went without prescription medication (most recent): Other | 0 = No; 1 = Yes |
| 60 | `reason_rx_dont_0m` | float64 | 6,943 | Went without prescription medication (most recent): don't know reason | 0 = No; 1 = Yes |
| 61 | `rx_num_mod_0m` | float64 | 19,590 | Number of prescription meds currently taking, truncated at 2*99th percentile |  |
| 62 | `rx_any_0m` | float64 | 19,603 | Currently taking any prescription medications | 0 = No; 1 = Yes |
| 63 | `need_dent_0m` | float64 | 20,945 | Needed dental care in the last six months | 0 = No; 1 = Yes |
| 64 | `needmet_qn_dent_0m` | float64 | 16,076 | Got all needed dental care, last six months, original question | 1 = Yes; 2 = No; 3 = I didn't need care |
| 65 | `needmet_dent_0m` | float64 | 20,499 | Got all needed dental care in last six months, if prescriptions needed | 0 = No; 1 = Yes |
| 66 | `doc_any_0m` | float64 | 20,965 | Any primary care visits | 0 = No; 1 = Yes |
| 67 | `doc_num_mod_0m` | float64 | 20,908 | Number of primary care visits, truncated at 2*99th%ile |  |
| 68 | `er_any_0m` | float64 | 20,940 | Any ER visits | 0 = No; 1 = Yes |
| 69 | `er_num_mod_0m` | float64 | 20,893 | Number of ER visits, truncated at 2*99th%ile |  |
| 70 | `er_noner_0m` | float64 | 20,449 | Used emergency room for non-emergency care | 0 = No; 1 = Yes |
| 71 | `reason_er_need_0m` | float64 | 2,734 | Went to ER (reason): needed emergency care | 0 = No; 1 = Yes |
| 72 | `reason_er_closed_0m` | float64 | 2,734 | Went to ER (reason): clinics closed | 0 = No; 1 = Yes |
| 73 | `reason_er_apt_0m` | float64 | 2,734 | Went to ER (reason): couldn't get doctor's appointment | 0 = No; 1 = Yes |
| 74 | `reason_er_doc_0m` | float64 | 2,734 | Went to ER (reason): didn't have personal doctor | 0 = No; 1 = Yes |
| 75 | `reason_er_copay_0m` | float64 | 2,734 | Went to ER (reason): couldn't afford copay to see a doctor | 0 = No; 1 = Yes |
| 76 | `reason_er_go_0m` | float64 | 2,734 | Went to ER (reason): didn't know where else to go | 0 = No; 1 = Yes |
| 77 | `reason_er_other_0m` | float64 | 2,734 | Went to ER (reason): other reason | 0 = No; 1 = Yes |
| 78 | `reason_er_rx_0m` | float64 | 2,734 | Went to ER (reason): needed prescription drug | 0 = No; 1 = Yes |
| 79 | `reason_er_dont_0m` | float64 | 2,734 | Went to ER (reason): don't know | 0 = No; 1 = Yes |
| 80 | `hosp_any_0m` | float64 | 20,919 | Any hospital visits | 0 = No; 1 = Yes |
| 81 | `hosp_num_mod_0m` | float64 | 20,889 | Number hospital visits, truncated at 2*99th%ile |  |
| 82 | `total_hosp_0m` | float32 | 3,364 | Total days spent in hospital, last 6 months |  |
| 83 | `cost_rx_oop_0m` | float32 | 17,530 | Average out of pocket monthly costs for prescription medicine |  |
| 84 | `cost_tot_oop_0m` | float32 | 19,221 | Total out of pocket costs for medical care, last 6 months (original version) |  |
| 85 | `cost_any_oop_0m` | float64 | 19,221 | Any out of pocket costs for medical care in the past 6 months | 0 = No; 1 = Yes |
| 86 | `cost_borrow_0m` | float64 | 20,807 | Borrowed money/skipped bills to pay health care bills in last 6 months? | 0 = No; 1 = Yes |
| 87 | `cost_any_owe_0m` | float64 | 20,933 | Currently owe money for medical expenses | 0 = No; 1 = Yes |
| 88 | `cost_tot_owe_0m` | float32 | 18,038 | Total amount currently owed for medical expenses |  |
| 89 | `cost_refused_0m` | float64 | 20,109 | Have you been refused care because you owed money for a past treatment? | 0 = No; 1 = Yes |
| 90 | `health_gen_0m` | float64 | 20,511 | Overall health | 5 = excellent; 4 = very good; 3 = good; 2 = fair; 1 = poor |
| 91 | `health_gen_bin_0m` | float64 | 20,511 | Overall health (bins) | 0 = exc/vg/g; 1 = fair/poor |
| 92 | `baddays_phys_0m` | float64 | 19,210 | Number of days (out of past 30) when physical health not good |  |
| 93 | `baddays_ment_0m` | float64 | 19,218 | Number of days (out of past 30) when mental health not good |  |
| 94 | `baddays_tot_0m` | float64 | 19,319 | Number of days (out of past 30) when poor health impaired regular activities |  |
| 95 | `health_chg_0m` | float64 | 20,710 | How has your health changed: past 6 months | 1 = better; 2 = same; 3 = worse |
| 96 | `health_chg_bin_0m` | float64 | 20,710 | How has your health changed: past 6 months (bins) | 0 = better/same; 1 = worse |
| 97 | `dia_dx_0m` | float64 | 21,109 | Ever been told by a health professional that you have: Diabetes | 0 = NOT Diagnosed; 1 = Diagnosed |
| 98 | `ast_dx_0m` | float64 | 21,109 | Ever been told by a health professional that you have: Asthma | 0 = NOT Diagnosed; 1 = Diagnosed |
| 99 | `hbp_dx_0m` | float64 | 21,109 | Ever been told by a health professional that you have: High blood pressure | 0 = NOT Diagnosed; 1 = Diagnosed |
| 100 | `emp_dx_0m` | float64 | 21,109 | Ever been told by a health professional that you have: COPD | 0 = NOT Diagnosed; 1 = Diagnosed |
| 101 | `chf_dx_0m` | float64 | 21,109 | Ever been told by a health professional that you have: Congestive Heart Failure | 0 = NOT Diagnosed; 1 = Diagnosed |
| 102 | `dep_dx_0m` | float64 | 21,109 | Ever been told by a health professional that you have: Depression or Anxiety | 0 = NOT Diagnosed; 1 = Diagnosed |
| 103 | `female_0m` | float64 | 20,905 | Female: 0m survey | 0 = Male; 1 = Female |
| 104 | `birthyear_0m` | float64 | 20,416 | Birth year: 0m survey |  |
| 105 | `employ_0m` | float64 | 20,555 | Currently employed | 0 = No; 1 = Yes |
| 106 | `employ_det_0m` | float64 | 20,539 | Currently employed or self-employed | 1 = Yes, employed; 2 = Yes, self-employed; 3 = not employed; 4 = retired |
| 107 | `hhinc_cat_0m` | float64 | 19,997 | Household income category | 1 = $0; 2 = $1-$2500; 3 = $2501-$5000; 4 = $5001-$7500; 5 = $7501-$10000; 6 = $10001-$12500; 7 = $12501-$15000; 8 = $15001-$17500; 9 = $17501-$20000; 10 = $20001-$22500; 11 = $22501-$25000; 12 = $25001-$27500; ... (22 codes in all) |
| 108 | `race_hisp_0m` | float64 | 20,844 | Self-describe as Spanish, Hispanic or Latino? | 0 = No; 1 = Yes |
| 109 | `race_white_0m` | float64 | 21,106 | Self-identify as: white | 0 = No; 1 = Yes |
| 110 | `race_black_0m` | float64 | 21,107 | Self-identify as: black | 0 = No; 1 = Yes |
| 111 | `race_amerindian_0m` | float64 | 21,107 | Self-identify as: American Indian or Alaska Native | 0 = No; 1 = Yes |
| 112 | `race_asian_0m` | float64 | 21,107 | Self-identify as: asian | 0 = No; 1 = Yes |
| 113 | `race_pacific_0m` | float64 | 21,107 | Self-identify as: native hawaiian or pacific islander | 0 = No; 1 = Yes |
| 114 | `race_other_qn_0m` | float64 | 21,101 | Self-identify as: other race | 0 = No; 1 = Yes |
| 115 | `employ_hrs_0m` | float64 | 20,845 | Average hrs worked/week | 1 = don't currently work; 2 = work <20 hrs/week; 3 = work 20-29 hrs/week; 4 = work 30+ hrs/week |
| 116 | `edu_0m` | float64 | 20,258 | Highest level of education completed | 1 = less than hs; 2 = hs diploma or GED; 3 = vocational or 2-year degree; 4 = 4-year degree |
| 117 | `living_arrange_0m` | float64 | 18,546 | Current living arrangement | 1 = Live alone; 2 = Live with partner/spouse; 3 = Live with parents; 4 = Live with other relatives; 5 = Live with friends; 6 = Other |
| 118 | `hhsize_0m` | float32 | 18,815 | Household Size (adults and children) |  |
| 119 | `hhinc_pctfpl_0m` | float32 | 17,885 | Household income as percent of federal poverty line |  |
| 120 | `num19_0m` | float64 | 19,883 | Number of family members under 19 living in house |  |
| 121 | `num19_hi_0m` | float64 | 12,157 | Number of family members under age 19 living in house: insurance status | 1 = All under 19 insured; 2 = Some under 19 insured; 3 = None under 19 insured |
| 122 | `cost_tot_oop_correct_0m` | float32 | 19,221 | Total out of pocket costs for medical care, last 6 months (corrected version) |  |
| 123 | `cost_medical_oop_0m` | float32 | 17,628 | In the last 6 months, how much money did you spend on medical care? |  |

## `oregonhie_survey6m_vars.csv`

Source file: `oregon_puf/OHIE_Public_Use_Files/OHIE_Data/oregonhie_survey6m_vars.dta`. Training rows: 59,937.

| # | Column | Stored type | Present | Label in the file | Codes |
|---|---|---|---|---|---|
| 1 | `person_id` | float32 | 59,937 | Scrambled individual identifier |  |
| 2 | `sample_6m` | int8 | 59,937 | Six month mail survey sample (individual was mailed a six month survey) | 0 = NOT in 6m mail survey sample; 1 = In 6m mail survey sample |
| 3 | `wave_survey6m` | float64 | 47,002 | Survey mailing wave for 6m survey | 1 = Survey Draw 1; 2 = Survey Draw 2; 3 = Survey Draw 3; 4 = Survey Draw 4; 5 = Survey Draw 5; 6 = Survey Draw 6; 7 = Survey Draw 7; 8 = Survey Draw 8 |
| 4 | `dt_mail_6m` | float64 | 10,392 | Date of first survey mailing 6m |  |
| 5 | `returned_6m` | float64 | 10,392 | Returned survey -- Six-month | 0 = No; 1 = Yes |
| 6 | `dt_returned_6m` | float32 | 5,057 | Survey return date -- Six-month |  |
| 7 | `ret_mode_6m` | str | 5,057 | Method of survey return -- Six-month |  |
| 8 | `surv_lang_6m` | str | 5,057 | Survey language -- 6m |  |
| 9 | `in_survey_6m` | float64 | 46,684 | Has 6m survey data | 0 = No; 1 = Yes |
| 10 | `weight_6m` | float32 | 9,375 | Adjusted pr weight for 6 month sample |  |
| 11 | `ins_any_6m` | float64 | 4,972 | Currently have any type of insurance | 0 = No; 1 = Yes |
| 12 | `ins_ohp_6m` | float64 | 4,972 | Currently have OHP insurance | 0 = No; 1 = Yes |
| 13 | `ins_medicare_6m` | float64 | 5,057 | Currently have Medicare | 0 = No; 1 = Yes |
| 14 | `ins_employer_6m` | float64 | 5,057 | Currently have employer health plan | 0 = No; 1 = Yes |
| 15 | `ins_privpay_6m` | float64 | 5,057 | Currently have private insurance | 0 = No; 1 = Yes |
| 16 | `ins_othcov_6m` | float64 | 5,057 | Currently have other insurance coverage | 0 = No; 1 = Yes |
| 17 | `ins_noins_6m` | float64 | 5,057 | Currently have no insurance | 0 = No; 1 = Yes |
| 18 | `ins_months_6m` | float64 | 5,005 | For how many of the last 6 months did you have insurance? | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months |
| 19 | `usual_place_6m` | float64 | 4,959 | Have usual place of care | 0 = No; 1 = Yes |
| 20 | `usual_care_6m` | float64 | 3,289 | Usual place for medical care | 1 = private clinic; 2 = public clinic; 3 = hospital-based clinic; 4 = hospital ER; 5 = urgent care clinic; 6 = other place; 7 = don't have usual place |
| 21 | `usual_clinic_6m` | float64 | 4,610 | Usual place of care is clinic | 0 = No; 1 = Yes |
| 22 | `usual_doc_6m` | float64 | 5,007 | Have personal doctor | 0 = No; 1 = Yes |
| 23 | `need_med_6m` | float64 | 5,006 | Needed medical care in the last six months | 0 = No; 1 = Yes |
| 24 | `needmet_qn_med_6m` | float64 | 3,870 | Got all needed medical care, last six months, original question | 1 = Yes; 2 = No; 3 = Didn't need care |
| 25 | `needmet_med_6m` | float64 | 4,847 | Got all needed medical care in last six months, if care needed | 0 = No; 1 = Yes |
| 26 | `reason_care_cost_6m` | float64 | 2,108 | Went without care (most recent): cost too much | 0 = No; 1 = Yes |
| 27 | `reason_care_ins_6m` | float64 | 2,108 | Went without care (most recent): no insurance | 0 = No; 1 = Yes |
| 28 | `reason_care_doc_6m` | float64 | 2,108 | Went without care (most recent): doc wouldn't take insurance | 0 = No; 1 = Yes |
| 29 | `reason_care_owe_6m` | float64 | 2,108 | Went without care (most recent): owed money to provider | 0 = No; 1 = Yes |
| 30 | `reason_care_apt_6m` | float64 | 2,108 | Went without care (most recent): couldn't get an appointment | 0 = No; 1 = Yes |
| 31 | `reason_care_closed_6m` | float64 | 2,108 | Went without care (most recent): office wasn't open | 0 = No; 1 = Yes |
| 32 | `reason_care_nodoc_6m` | float64 | 2,108 | Went without care (most recent): didn't have a doctor | 0 = No; 1 = Yes |
| 33 | `reason_care_other_6m` | float64 | 2,108 | Went without care (most recent): Other | 0 = No; 1 = Yes |
| 34 | `reason_care_dont_6m` | float64 | 2,108 | Went without care (most recent): don't know | 0 = No; 1 = Yes |
| 35 | `need_rx_6m` | float64 | 4,992 | Needed prescription medications in the last six months | 0 = No; 1 = Yes |
| 36 | `needmet_qn_rx_6m` | float64 | 3,802 | Got all needed prescriptions, last six months, original question | 1 = Yes; 2 = No; 3 = Didn't need care |
| 37 | `needmet_rx_6m` | float64 | 4,868 | Got all needed prescriptions in last six months, if prescriptions needed | 0 = No; 1 = Yes |
| 38 | `reason_rx_cost_6m` | float64 | 1,549 | Went without prescription medication (most recent): cost too much | 0 = No; 1 = Yes |
| 39 | `reason_rx_ins_6m` | float64 | 1,549 | Went without prescription medication (most recent): no insurance | 0 = No; 1 = Yes |
| 40 | `reason_rx_doc_6m` | float64 | 1,549 | Went without prescription medication (most recent): didn't have doctor | 0 = No; 1 = Yes |
| 41 | `reason_rx_get_6m` | float64 | 1,549 | Went without prescription medication (most recent): couldn't get prescription | 0 = No; 1 = Yes |
| 42 | `reason_rx_pharm_6m` | float64 | 1,549 | Went without prescription medication (most recent): couldn't get to pharmacy | 0 = No; 1 = Yes |
| 43 | `reason_rx_other_6m` | float64 | 1,549 | Went without prescription medication (most recent): Other | 0 = No; 1 = Yes |
| 44 | `reason_rx_dont_6m` | float64 | 1,549 | Went without prescription medication (most recent): don't know reason | 0 = No; 1 = Yes |
| 45 | `rx_any_6m` | float64 | 4,647 | Currently taking any prescription medications | 0 = No; 1 = Yes |
| 46 | `rx_num_mod_6m` | float64 | 4,645 | Number of prescription meds currently taking, truncated at 2*99th percentile |  |
| 47 | `need_dent_6m` | float64 | 4,980 | Needed dental care in the last six months | 0 = No; 1 = Yes |
| 48 | `needmet_qn_dent_6m` | float64 | 3,777 | Got all needed dental care, last six months, original question | 1 = Yes; 2 = No; 3 = Didn't need care |
| 49 | `needmet_dent_6m` | float64 | 4,912 | Got all needed dental care in last six months, if dental care needed | 0 = No; 1 = Yes |
| 50 | `doc_any_6m` | float64 | 4,999 | Any primary care visits | 0 = No; 1 = Yes |
| 51 | `doc_num_mod_6m` | float64 | 4,985 | Num prim. care visits, truncated at 2*99th%ile |  |
| 52 | `er_any_6m` | float64 | 5,000 | Any ER visits | 0 = No; 1 = Yes |
| 53 | `er_num_mod_6m` | float64 | 4,991 | Num of ER visits, truncated at 2*99th%ile |  |
| 54 | `er_noner_6m` | float64 | 5,007 | Used ER for non-ER care | 0 = No; 1 = Yes |
| 55 | `reason_er_need_6m` | float64 | 444 | Went to ER (reason): needed emergency care | 0 = No; 1 = Yes |
| 56 | `reason_er_insure_6m` | float64 | 444 | Went to ER (reason): didn't have insurance | 0 = No; 1 = Yes |
| 57 | `reason_er_closed_6m` | float64 | 444 | Went to ER (reason): clinics closed | 0 = No; 1 = Yes |
| 58 | `reason_er_apt_6m` | float64 | 444 | Went to ER (reason): couldn't get doctor's appointment | 0 = No; 1 = Yes |
| 59 | `reason_er_doc_6m` | float64 | 444 | Went to ER (reason): didn't have personal doctor | 0 = No; 1 = Yes |
| 60 | `reason_er_copay_6m` | float64 | 444 | Went to ER (reason): couldn't afford copay to see a doctor | 0 = No; 1 = Yes |
| 61 | `reason_er_go_6m` | float64 | 444 | Went to ER (reason): didn't know where else to go | 0 = No; 1 = Yes |
| 62 | `reason_er_other_6m` | float64 | 444 | Went to ER (reason): other reason | 0 = No; 1 = Yes |
| 63 | `reason_er_rx_6m` | float64 | 444 | Went to ER (reason): needed prescription drug | 0 = No; 1 = Yes |
| 64 | `reason_er_dont_6m` | float64 | 444 | Went to ER (reason): don't know | 0 = No; 1 = Yes |
| 65 | `hosp_any_6m` | float64 | 4,994 | Any hospital visits | 0 = No; 1 = Yes |
| 66 | `hosp_num_mod_6m` | float64 | 4,990 | Number hospital visits, truncated at 2*99th%ile |  |
| 67 | `total_hosp_6m` | float64 | 800 | Total days spent in hospital, last 6 months |  |
| 68 | `med_qual_6m` | float64 | 4,955 | Quality of medical care recieved in past 6 months | 5 = excellent; 4 = very good; 3 = good; 2 = fair; 1 = poor; 0 = no care |
| 69 | `cost_any_oop_6m` | float64 | 4,996 | Any out of pocket costs for medical care in the past 6 months | 0 = No; 1 = Yes |
| 70 | `cost_doc_oop_6m` | float32 | 4,219 | Out of pocket costs for doctors visits, clinics or health centers, past 6 months |  |
| 71 | `cost_er_oop_6m` | float32 | 3,528 | Out of pocket costs for emergency room or overnight hospital care, past 6 months |  |
| 72 | `cost_rx_oop_6m` | float32 | 4,243 | Out of pocket costs for prescription medicine, past 6 months |  |
| 73 | `cost_oth_oop_6m` | float32 | 3,328 | Out of pocket costs for other medical care, past 6 months |  |
| 74 | `cost_tot_oop_6m` | float32 | 4,733 | Total out of pocket costs for medical care, last 6 months |  |
| 75 | `cost_any_owe_6m` | float64 | 4,997 | Currently owe money for medical expenses | 0 = No; 1 = Yes |
| 76 | `cost_tot_owe_6m` | float32 | 4,277 | Total amount currently owed for medical expenses |  |
| 77 | `cost_borrow_6m` | float64 | 4,994 | Borrowed money/skipped bills to pay health care bills in last 6 months? | 0 = No; 1 = Yes |
| 78 | `cost_refused_6m` | float64 | 4,755 | Have you been refused care because you owed money for a past treatment? | 0 = No; 1 = Yes |
| 79 | `happiness_6m` | float64 | 4,998 | Current overall happiness | 1 = very; 2 = pretty happy; 3 = not too happy |
| 80 | `health_gen_6m` | float64 | 4,968 | Overall health | 5 = excellent; 4 = very good; 3 = good; 2 = fair; 1 = poor |
| 81 | `health_gen_bin_6m` | float64 | 4,968 | Overall health (bins) | 0 = exc/vg/g; 1 = fair/poor |
| 82 | `health_chg_6m` | float64 | 4,997 | How has your health changed: past 6 months | 1 = better; 2 = same; 3 = worse |
| 83 | `health_chg_bin_6m` | float64 | 4,997 | How has your health changed: past 6 months (bins) | 0 = better/same; 1 = worse |
| 84 | `baddays_phys_6m` | float64 | 4,532 | Number of days (out of past 30) when physical health not good |  |
| 85 | `baddays_ment_6m` | float64 | 4,547 | Number of days (out of past 30) when mental health not good |  |
| 86 | `baddays_tot_6m` | float64 | 4,592 | Number of days (out of past 30) when poor health impaired regular activities |  |
| 87 | `dep_sad_6m` | float64 | 4,964 | How often have you felt down, depressed, hopeless (past 2 weeks) | 1 = not at all; 2 = several days; 3 = more than half the days; 4 = nearly every day |
| 88 | `dep_interest_6m` | float64 | 4,962 | How often have you been disinterested in doing things (past 2 weeks) | 1 = not at all; 2 = several days; 3 = more than half the days; 4 = nearly every day |
| 89 | `dia_dx_6m` | float64 | 5,057 | Ever been told by a health professional that you have: Diabetes | 0 = NOT Diagnosed; 1 = Diagnosed |
| 90 | `ast_dx_6m` | float64 | 5,057 | Ever been told by a health professional that you have: Asthma | 0 = NOT Diagnosed; 1 = Diagnosed |
| 91 | `hbp_dx_6m` | float64 | 5,057 | Ever been told by a health professional that you have: High blood pressure | 0 = NOT Diagnosed; 1 = Diagnosed |
| 92 | `emp_dx_6m` | float64 | 5,057 | Ever been told by a health professional that you have: COPD | 0 = NOT Diagnosed; 1 = Diagnosed |
| 93 | `ami_dx_6m` | float64 | 5,057 | Ever been told by a health professional that you have: Angina/heart attack | 0 = NOT Diagnosed; 1 = Diagnosed |
| 94 | `chf_dx_6m` | float64 | 5,057 | Ever been told by a health professional that you have: Congestive Heart Failure | 0 = NOT Diagnosed; 1 = Diagnosed |
| 95 | `dep_dx_6m` | float64 | 5,057 | Ever been told by a health professional that you have: Depression or Anxiety | 0 = NOT Diagnosed; 1 = Diagnosed |
| 96 | `chl_dx_6m` | float64 | 5,057 | Ever been told by a health professional that you have: High Cholesterol | 0 = NOT Diagnosed; 1 = Diagnosed |
| 97 | `kid_dx_6m` | float64 | 5,057 | Ever been told by a health professional that you have: Kidney Problems | 0 = NOT Diagnosed; 1 = Diagnosed |
| 98 | `dia_rx_6m` | float64 | 5,057 | Last six months, have you taken medication for: Diabetes | 0 = Have NOT taken medication; 1 = Have taken medication |
| 99 | `ast_rx_6m` | float64 | 5,057 | Last six months, have you taken medication for: Asthma | 0 = Have NOT taken medication; 1 = Have taken medication |
| 100 | `hbp_rx_6m` | float64 | 5,057 | Last six months, have you taken medication for: High blood pressure | 0 = Have NOT taken medication; 1 = Have taken medication |
| 101 | `emp_rx_6m` | float64 | 5,057 | Last six months, have you taken medication for: COPD | 0 = Have NOT taken medication; 1 = Have taken medication |
| 102 | `ami_rx_6m` | float64 | 5,057 | Last six months, have you taken medication for: Angina/heart attack | 0 = Have NOT taken medication; 1 = Have taken medication |
| 103 | `chf_rx_6m` | float64 | 5,057 | Last six months, have you taken medication for: Congestive Heart Failure | 0 = Have NOT taken medication; 1 = Have taken medication |
| 104 | `dep_rx_6m` | float64 | 5,057 | Last six months, have you taken medication for: Depression or Anxiety | 0 = Have NOT taken medication; 1 = Have taken medication |
| 105 | `chl_rx_6m` | float64 | 5,057 | Last six months, have you taken medication for: High Cholesterol | 0 = Have NOT taken medication; 1 = Have taken medication |
| 106 | `kid_rx_6m` | float64 | 5,057 | Last six months, have you taken medication for: Kidney Problems | 0 = Have NOT taken medication; 1 = Have taken medication |
| 107 | `smk_ever_6m` | float64 | 5,011 | Have you smoked at least 100 cigarettes in your entire life? | 0 = No; 1 = Yes |
| 108 | `smk_curr_6m` | float64 | 4,864 | Do you currently smoke cigarettes? | 1 = every day; 2 = some days; 3 = not at all |
| 109 | `smk_avg_mod_6m` | float64 | 4,137 | Average number of cigarettes smoked per day, truncated at 2*99th%ile |  |
| 110 | `female_6m` | float64 | 5,032 | Female: 6m survey | 0 = Male; 1 = Female |
| 111 | `birthyear_6m` | float64 | 4,905 | Birth year: 6m survey |  |
| 112 | `employ_hrs_6m` | float64 | 4,994 | Average hrs worked/week | 1 = don't currently work; 2 = work <20 hrs/week; 3 = work 20-29 hrs/week; 4 = work 30+ hrs/week |
| 113 | `employ_det_6m` | float64 | 4,953 | Currently employed or self-employed | 1 = Yes, employed; 2 = Yes, self-employed; 3 = not employed; 4 = retired |
| 114 | `employ_6m` | float64 | 4,953 | Currently employed | 0 = No; 1 = Yes |
| 115 | `hhinc_cat_6m` | float64 | 4,863 | Household income category | 1 = $0; 2 = $1-$2500; 3 = $2501-$5000; 4 = $5001-$7500; 5 = $7501-$10000; 6 = $10001-$12500; 7 = $12501-$15000; 8 = $15001-$17500; 9 = $17501-$20000; 10 = $20001-$22500; 11 = $22501-$25000; 12 = $25001-$27500; ... (22 codes in all) |
| 116 | `race_hisp_6m` | float64 | 4,962 | Self-identify as Spanish, Hispanic or Latino? | 0 = No; 1 = Yes |
| 117 | `race_white_6m` | float64 | 5,057 | Self-identify as: white | 0 = No; 1 = Yes |
| 118 | `race_black_6m` | float64 | 5,057 | Self-identify as: black | 0 = No; 1 = Yes |
| 119 | `race_amerindian_6m` | float64 | 5,057 | Self-identify as: American Indian or Alaska Native | 0 = No; 1 = Yes |
| 120 | `race_asian_6m` | float64 | 5,057 | Self-identify as: asian | 0 = No; 1 = Yes |
| 121 | `race_pacific_6m` | float64 | 5,057 | Self-identify as: native hawaiian or pacific islander | 0 = No; 1 = Yes |
| 122 | `race_other_qn_6m` | float64 | 5,057 | Self-identify as: other race | 0 = No; 1 = Yes |
| 123 | `edu_6m` | float64 | 4,824 | Highest level of education completed | 1 = less than hs; 2 = hs diploma or GED; 3 = vocational or 2-year degree; 4 = 4-year degree |
| 124 | `live_partner_6m` | float64 | 5,057 | Live with partner | 0 = No; 1 = Yes |
| 125 | `live_alone_6m` | float64 | 5,057 | Live alone | 0 = No; 1 = Yes |
| 126 | `live_parents_6m` | float64 | 5,057 | Live with parents | 0 = No; 1 = Yes |
| 127 | `live_relatives_6m` | float64 | 5,057 | Live with other relatives (non-spouse/partner, non-parents) including children | 0 = No; 1 = Yes |
| 128 | `live_friends_6m` | float64 | 5,057 | Live with friends or roommates | 0 = No; 1 = Yes |
| 129 | `live_other_6m` | float64 | 5,056 | Other living arrangement | 0 = No; 1 = Yes |
| 130 | `hhsize_6m` | float64 | 4,842 | Household Size (adults and children) |  |
| 131 | `hhinc_pctfpl_6m` | float32 | 4,604 | Household income as percent of federal poverty line |  |
| 132 | `num19_6m` | float64 | 4,886 | Number of family members under 19 living in house |  |
| 133 | `num19_hi_6m` | float64 | 3,179 | Number of family members under age 19 living in house: insurance status | 1 = All under 19 insured; 2 = Some under 19 insured; 3 = None under 19 insured |

## `oregonhie_survey12m_vars.csv`

Source file: `oregon_puf/OHIE_Public_Use_Files/OHIE_Data/oregonhie_survey12m_vars.dta`. Training rows: 59,937.

| # | Column | Stored type | Present | Label in the file | Codes |
|---|---|---|---|---|---|
| 1 | `person_id` | float32 | 59,937 | Scrambled individual identifier |  |
| 2 | `sample_12m` | int8 | 59,937 | Twelve month mail survey sample (individual was mailed a twelve month survey) | 0 = NOT in 12m mail survey sample; 1 = In 12m mail survey sample |
| 3 | `dt_mail_12m` | float64 | 46,684 | Date of first survey mailing 12m | 18073 = 25jun2009; 18087 = 09jul2009; 18098 = 20jul2009; 18112 = 03aug2009; 18115 = 06aug2009; 18120 = 11aug2009; 18123 = 14aug2009 |
| 4 | `dt_returned_12m` | float32 | 19,017 | Survey return date -- 12m |  |
| 5 | `ret_mode_12m` | str | 19,017 | Method of survey return -- 12m |  |
| 6 | `returned_12m` | float64 | 46,684 | Returned survey -- 12m | 0 = No; 1 = Yes |
| 7 | `surv_lang_12m` | str | 19,017 | Survey language -- 12m |  |
| 8 | `in_survey_12m` | float64 | 46,684 | Has 12m survey data | 0 = No; 1 = Yes |
| 9 | `sample_12m_resp` | int8 | 59,937 | 12 Month Mail Survey Responder | 0 = NOT a 12m mail survey responder; 1 = 12m mail survey responder |
| 10 | `sample_12m_nonresp` | int8 | 59,937 | 12 Month Mail Survey Non-Responder | 0 = NOT a 12m mail survey nonresponder; 1 = 12m mail survey nonresponder |
| 11 | `sample_12m_nonzeroweight` | int8 | 59,937 | 12 Month Mail Survey Sample - Non-Zero Weights | 0 = NOT a non-zero weight member of 12m mail survey sample; 1 = Non-zero weight member of 12m mail survey sample |
| 12 | `weight_intensive_12m` | float32 | 46,684 | 12-month weights for the intensive follow-up |  |
| 13 | `weight_newlottery_12m` | float32 | 46,684 | 12-month weights for the new lottery |  |
| 14 | `weight_12m` | float32 | 46,684 | Final 12-month weights |  |
| 15 | `wave_survey12m` | float64 | 47,002 | Survey wave for 12m survey- adjusted for simultaneous mailing of waves 7 and 8 | 1 = Survey Draw 1; 2 = Survey Draw 2; 3 = Survey Draw 3; 4 = Survey Draw 4; 5 = Survey Draw 5; 6 = Survey Draw 6; 7 = Survey Draws 7 & 8 |
| 16 | `protocol_12m` | float32 | 46,684 | 12m mail survey - basic or intensive protocol group | 1 = Basic; 2 = Intensive |
| 17 | `ins_any_12m` | float64 | 18,708 | Currently have any type of insurance | 0 = No; 1 = Yes |
| 18 | `ins_ohp_12m` | float64 | 18,708 | Currently have OHP insurance | 0 = No; 1 = Yes |
| 19 | `ins_medicare_12m` | float64 | 19,017 | Currently have Medicare | 1 = Yes; 0 = No |
| 20 | `ins_employer_12m` | float64 | 19,017 | Currently have employer health plan | 1 = Yes; 0 = No |
| 21 | `ins_privpay_12m` | float64 | 19,017 | Currently have private insurance | 1 = Yes; 0 = No |
| 22 | `ins_othcov_12m` | float64 | 19,017 | Currently have other insurance coverage | 1 = Yes; 0 = No |
| 23 | `ins_noins_12m` | float64 | 19,017 | Currently have no insurance | 1 = Yes; 0 = No |
| 24 | `ins_private_12m` | float64 | 18,708 | Have private insurance | 0 = No; 1 = Yes |
| 25 | `ins_other_12m` | float64 | 18,708 | Currently have other type of insurance | 0 = No; 1 = Yes |
| 26 | `ins_months_12m` | float64 | 18,785 | For how many of the last 6 months did you have insurance? | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months |
| 27 | `usual_place_12m` | float64 | 18,702 | Have usual place of care | 0 = No; 1 = Yes |
| 28 | `usual_care_12m` | float64 | 12,581 | Usual place for medical care | 1 = private clinic; 2 = public clinic; 3 = hospital-based clinic; 4 = hospital ER; 5 = urgent care clinic; 6 = other place; 7 = don't have usual place |
| 29 | `usual_clinic_12m` | float64 | 17,281 | Usual place of care is clinic | 0 = No; 1 = Yes |
| 30 | `usual_doc_12m` | float64 | 18,823 | Have personal doctor | 0 = No; 1 = Yes |
| 31 | `need_med_12m` | float64 | 18,809 | Needed medical care in the last six months | 0 = No; 1 = Yes |
| 32 | `needmet_qn_med_12m` | float64 | 14,823 | Got all needed medical care, last six months, original question | 1 = Yes; 2 = No; 3 = Didn't need care |
| 33 | `needmet_med_12m` | float64 | 18,362 | Got all needed medical care in last 6 months, or no med care needed (original) | 0 = No; 1 = Yes |
| 34 | `reason_care_cost_12m` | float64 | 6,424 | Went without care (most recent): cost too much | 1 = Yes; 0 = No |
| 35 | `reason_care_ins_12m` | float64 | 6,424 | Went without care (most recent): no insurance | 1 = Yes; 0 = No |
| 36 | `reason_care_doc_12m` | float64 | 6,424 | Went without care (most recent): doc wouldn't take insurance | 1 = Yes; 0 = No |
| 37 | `reason_care_owe_12m` | float64 | 6,424 | Went without care (most recent): owed money to provider | 1 = Yes; 0 = No |
| 38 | `reason_care_apt_12m` | float64 | 6,424 | Went without care (most recent): couldn't get an appointment | 1 = Yes; 0 = No |
| 39 | `reason_care_closed_12m` | float64 | 6,424 | Went without care (most recent): office wasn't open | 1 = Yes; 0 = No |
| 40 | `reason_care_nodoc_12m` | float64 | 6,424 | Went without care (most recent): didn't have a doctor | 1 = Yes; 0 = No |
| 41 | `reason_care_other_12m` | float64 | 6,424 | Went without care (most recent): Other | 1 = Yes; 0 = No |
| 42 | `reason_care_dont_12m` | float64 | 6,424 | Went without care (most recent): don't know | 1 = Yes; 0 = No |
| 43 | `need_rx_12m` | float64 | 18,858 | Needed prescription medications in the last six months | 0 = No; 1 = Yes |
| 44 | `needmet_qn_rx_12m` | float64 | 13,887 | Got all needed prescriptions, last six months, original question | 1 = Yes; 2 = No; 3 = Didn't need care |
| 45 | `needmet_rx_12m` | float64 | 18,287 | Got all needed prescriptions in last 6 months, or no rx needed (original) | 0 = No; 1 = Yes |
| 46 | `reason_rx_cost_12m` | float64 | 4,710 | Went without prescription medication (most recent): cost too much | 1 = Yes; 0 = No |
| 47 | `reason_rx_ins_12m` | float64 | 4,710 | Went without prescription medication (most recent): no insurance | 1 = Yes; 0 = No |
| 48 | `reason_rx_doc_12m` | float64 | 4,710 | Went without prescription medication (most recent): didn't have doctor | 1 = Yes; 0 = No |
| 49 | `reason_rx_get_12m` | float64 | 4,710 | Went without prescription medication (most recent): couldn't get prescription | 1 = Yes; 0 = No |
| 50 | `reason_rx_pharm_12m` | float64 | 4,710 | Went without prescription medication (most recent): couldn't get to pharmacy | 1 = Yes; 0 = No |
| 51 | `reason_rx_other_12m` | float64 | 4,710 | Went without prescription medication (most recent): Other | 1 = Yes; 0 = No |
| 52 | `reason_rx_dont_12m` | float64 | 4,710 | Went without prescription medication (most recent): don't know reason | 1 = Yes; 0 = No |
| 53 | `rx_any_12m` | float64 | 14,685 | Currently taking any prescription medications | 0 = No; 1 = Yes |
| 54 | `rx_num_mod_12m` | float64 | 14,676 | Number of prescription meds currently taking, truncated at 2*99th percentile |  |
| 55 | `need_dent_12m` | float64 | 18,828 | Needed dental care in the last six months | 0 = No; 1 = Yes |
| 56 | `needmet_qn_dent_12m` | float64 | 14,311 | Got all needed dental care, last 6 months, original question | 1 = Yes; 2 = No; 3 = Didn't need care |
| 57 | `needmet_dent_12m` | float64 | 18,523 | Got all needed dental care in last 6 months, or no dental care needed (original) | 0 = No; 1 = Yes |
| 58 | `doc_any_12m` | float64 | 18,818 | Any primary care visits | 0 = No; 1 = Yes |
| 59 | `doc_num_mod_12m` | float64 | 18,777 | Num prim. care visits, truncated at 2*99th%ile |  |
| 60 | `er_any_12m` | float64 | 18,840 | Any ER visits | 0 = No; 1 = Yes |
| 61 | `er_num_mod_12m` | float64 | 18,813 | Num of ER visits, truncated at 2*99th%ile |  |
| 62 | `reason_er_need_12m` | float64 | 2,047 | Went to ER (reason): needed emergency care | 1 = Yes; 0 = No |
| 63 | `reason_er_insure_12m` | float64 | 2,047 | Went to ER (reason): didn't have insurance | 1 = Yes; 0 = No |
| 64 | `reason_er_closed_12m` | float64 | 2,047 | Went to ER (reason): clinics closed | 1 = Yes; 0 = No |
| 65 | `reason_er_apt_12m` | float64 | 2,047 | Went to ER (reason): couldn't get doctor's appointment | 1 = Yes; 0 = No |
| 66 | `reason_er_doc_12m` | float64 | 2,047 | Went to ER (reason): didn't have personal doctor | 1 = Yes; 0 = No |
| 67 | `reason_er_copay_12m` | float64 | 2,047 | Went to ER (reason): couldn't afford copay to see a doctor | 1 = Yes; 0 = No |
| 68 | `reason_er_go_12m` | float64 | 2,047 | Went to ER (reason): didn't know where else to go | 1 = Yes; 0 = No |
| 69 | `reason_er_other_12m` | float64 | 2,047 | Went to ER (reason): other reason | 1 = Yes; 0 = No |
| 70 | `reason_er_rx_12m` | float64 | 2,047 | Went to ER (reason): needed prescription drug | 1 = Yes; 0 = No |
| 71 | `reason_er_dont_12m` | float64 | 2,047 | Went to ER (reason): don't know | 1 = Yes; 0 = No |
| 72 | `er_noner_12m` | float64 | 18,853 | Used ER for non-ER care | 0 = No; 1 = Yes |
| 73 | `hosp_any_12m` | float64 | 18,879 | Any hospital visits | 0 = No; 1 = Yes |
| 74 | `hosp_num_mod_12m` | float64 | 18,849 | Number hospital visits, truncated at 2*99th%ile |  |
| 75 | `med_qual_12m` | float64 | 18,699 | Quality of medical care recieved in past 6 months | 5 = excellent; 4 = very good; 3 = good; 2 = fair; 1 = poor; 0 = no care |
| 76 | `med_qual_bin_12m` | float64 | 13,022 | Quality of medical care recieved in past 6 months (bins) | 0 = fair/poor; 1 = good/vgood/excellent |
| 77 | `cost_any_oop_12m` | float64 | 18,759 | Any out of pocket costs for medical care in the past 6 months | 0 = No; 1 = Yes |
| 78 | `cost_doc_oop_12m` | float32 | 17,160 | Out of pocket costs for doctors visits, clinics or health centers, past 6 months |  |
| 79 | `cost_er_oop_12m` | float32 | 16,702 | Out of pocket costs for emergency room or overnight hospital care, past 6 months |  |
| 80 | `cost_rx_oop_12m` | float32 | 17,159 | Out of pocket costs for prescription medicine, past 6 months |  |
| 81 | `cost_oth_oop_12m` | float32 | 16,312 | Out of pocket costs for other medical care, past 6 months |  |
| 82 | `cost_tot_oop_12m` | float32 | 18,199 | Total out of pocket costs for medical care, last 6 months |  |
| 83 | `cost_any_owe_12m` | float64 | 18,775 | Currently owe money for medical expenses | 0 = No; 1 = Yes |
| 84 | `cost_tot_owe_12m` | float32 | 15,391 | Total amount currently owed for medical expenses |  |
| 85 | `cost_borrow_12m` | float64 | 18,746 | Borrowed money/skipped bills to pay health care bills in last 6 months? | 0 = No; 1 = Yes |
| 86 | `cost_refused_12m` | float64 | 18,066 | Have you been refused care because you owed money for a past treatment? | 0 = No; 1 = Yes |
| 87 | `happiness_12m` | float64 | 18,753 | Current overall happiness | 1 = very; 2 = pretty happy; 3 = not too happy |
| 88 | `health_gen_12m` | float64 | 18,717 | Overall health | 5 = excellent; 4 = very good; 3 = good; 2 = fair; 1 = poor |
| 89 | `health_gen_bin_12m` | float64 | 18,717 | Overall health (bins) | 0 = exc/vg/g; 1 = fair/poor |
| 90 | `health_chg_12m` | float64 | 18,764 | How has your health changed: past 6 months | 1 = better; 2 = same; 3 = worse |
| 91 | `health_chg_bin_12m` | float64 | 18,764 | How has your health changed: past 6 months (bins) | 0 = better/same; 1 = worse |
| 92 | `baddays_phys_12m` | float64 | 17,132 | Number of days (out of past 30) when physical health not good |  |
| 93 | `baddays_ment_12m` | float64 | 17,281 | Number of days (out of past 30) when mental health not good |  |
| 94 | `baddays_tot_12m` | float64 | 17,508 | Number of days (out of past 30) when poor health impaired regular activities |  |
| 95 | `health_work_12m` | float64 | 18,672 | Physical, mental or emotional problem currently limits ability to work | 0 = No; 1 = Yes |
| 96 | `physical_act_12m` | float64 | 18,646 | Physical activity, compared to those same age | 1 = more active; 2 = same; 3 = less active |
| 97 | `dep_interest_12m` | float64 | 18,674 | How often have you been disinterested in doing things (past 2 weeks) | 1 = not at all; 2 = several days; 3 = more than half the days; 4 = nearly every day |
| 98 | `dep_sad_12m` | float64 | 18,716 | How often have you felt down, depressed, hopeless (past 2 weeks) | 1 = not at all; 2 = several days; 3 = more than half the days; 4 = nearly every day |
| 99 | `dia_dx_12m` | float64 | 15,516 | Ever been told by a health professional that you have: Diabetes/Sugar diabetes | 0 = NOT Diagnosed; 1 = Diagnosed |
| 100 | `ast_dx_12m` | float64 | 15,563 | Ever been told by a health professional that you have: Asthma | 0 = NOT Diagnosed; 1 = Diagnosed |
| 101 | `hbp_dx_12m` | float64 | 16,274 | Ever been told by a health professional that you have: High blood pressure | 0 = NOT Diagnosed; 1 = Diagnosed |
| 102 | `emp_dx_12m` | float64 | 15,121 | Ever been told by a health professional that you have: COPD | 0 = NOT Diagnosed; 1 = Diagnosed |
| 103 | `ami_dx_12m` | float64 | 15,050 | Ever been told by a health professional that you have: Heart Disease/Angina/hear | 0 = NOT Diagnosed; 1 = Diagnosed |
| 104 | `chf_dx_12m` | float64 | 14,759 | Ever been told by a health professional that you have: Congestive Heart Failure | 0 = NOT Diagnosed; 1 = Diagnosed |
| 105 | `dep_dx_12m` | float64 | 16,702 | Ever been told by a health professional that you have: Depression or Anxiety | 0 = NOT Diagnosed; 1 = Diagnosed |
| 106 | `chl_dx_12m` | float64 | 15,836 | Ever been told by a health professional that you have: High Cholesterol | 0 = NOT Diagnosed; 1 = Diagnosed |
| 107 | `kid_dx_12m` | float64 | 15,029 | Ever been told by a health professional that you have: Kidney Problems | 0 = NOT Diagnosed; 1 = Diagnosed |
| 108 | `dia_rx_12m` | float64 | 15,610 | Last six months, have you taken medication for: Diabetes/Sugar diabetes | 0 = Have NOT taken medication; 1 = Have taken medication |
| 109 | `ast_rx_12m` | float64 | 15,551 | Last six months, have you taken medication for: Asthma | 0 = Have NOT taken medication; 1 = Have taken medication |
| 110 | `hbp_rx_12m` | float64 | 16,126 | Last six months, have you taken medication for: High blood pressure | 0 = Have NOT taken medication; 1 = Have taken medication |
| 111 | `emp_rx_12m` | float64 | 15,253 | Last six months, have you taken medication for: COPD | 0 = Have NOT taken medication; 1 = Have taken medication |
| 112 | `ami_rx_12m` | float64 | 15,235 | Last six months, have you taken medication for: Angina/heart attack | 0 = Have NOT taken medication; 1 = Have taken medication |
| 113 | `chf_rx_12m` | float64 | 15,069 | Last six months, have you taken medication for: Congestive Heart Failure | 0 = Have NOT taken medication; 1 = Have taken medication |
| 114 | `dep_rx_12m` | float64 | 16,271 | Last six months, have you taken medication for: Depression or Anxiety | 0 = Have NOT taken medication; 1 = Have taken medication |
| 115 | `chl_rx_12m` | float64 | 15,678 | Last six months, have you taken medication for: High Cholesterol | 0 = Have NOT taken medication; 1 = Have taken medication |
| 116 | `kid_rx_12m` | float64 | 15,159 | Last six months, have you taken medication for: Kidney Problems | 0 = Have NOT taken medication; 1 = Have taken medication |
| 117 | `chl_chk_12m` | float64 | 18,724 | Ever had cholesterol checked | 1 = Yes, last year; 2 = Yes, more than a year; 3 = Never |
| 118 | `dia_chk_12m` | float64 | 18,713 | Ever had diabetes checked | 1 = Yes, last year; 2 = Yes, more than a year; 3 = Never |
| 119 | `mam_chk_12m` | float64 | 11,146 | Ever had a mammogram | 1 = Yes, last year; 2 = Yes, more than a year; 3 = Never |
| 120 | `pap_chk_12m` | float64 | 11,135 | Ever had a pap smear | 1 = Yes, last year; 2 = Yes, more than a year; 3 = Never |
| 121 | `smk_ever_12m` | float64 | 18,634 | Have you smoked at least 100 cigarettes in your entire life? | 0 = No; 1 = Yes |
| 122 | `smk_curr_12m` | float64 | 18,507 | Do you currently smoke cigarettes? | 1 = every day; 2 = some days; 3 = not at all |
| 123 | `smk_avg_mod_12m` | float64 | 16,230 | Average number of cigarettes smoked per day, truncated at 2*99th%ile |  |
| 124 | `smk_quit_12m` | float64 | 7,924 | Advised by a health professional to quit smoking | 0 = No; 1 = Yes |
| 125 | `female_12m` | float64 | 18,954 | Female: 12m survey | 0 = Male; 1 = Female |
| 126 | `birthyear_12m` | float64 | 18,572 | Birth year: 12m survey |  |
| 127 | `employ_12m` | float64 | 18,461 | Currently employed | 0 = No; 1 = Yes |
| 128 | `employ_det_12m` | float64 | 18,461 | Currently employed or self-employed | 1 = Yes, employed; 2 = Yes, self-employed; 3 = not employed; 4 = retired |
| 129 | `employ_hrs_12m` | float64 | 18,772 | Average hrs worked/week | 1 = don't currently work; 2 = work <20 hrs/week; 3 = work 20-29 hrs/week; 4 = work 30+ hrs/week |
| 130 | `hhinc_cat_12m` | float64 | 17,982 | Household income category | 1 = $0; 2 = $1-$2500; 3 = $2501-$5000; 4 = $5001-$7500; 5 = $7501-$10000; 6 = $10001-$12500; 7 = $12501-$15000; 8 = $15001-$17500; 9 = $17501-$20000; 10 = $20001-$22500; 11 = $22501-$25000; 12 = $25001-$27500; ... (22 codes in all) |
| 131 | `hhinc_pctfpl_12m` | float32 | 17,110 | Household income as percent of federal poverty line |  |
| 132 | `race_hisp_12m` | float64 | 18,816 | Self-identify as Spanish, Hispanic or Latino? | 0 = No; 1 = Yes |
| 133 | `race_white_12m` | float64 | 19,017 | Self-identify as: white | 0 = No; 1 = Yes |
| 134 | `race_black_12m` | float64 | 19,016 | Self-identify as: black | 0 = No; 1 = Yes |
| 135 | `race_amerindian_12m` | float64 | 19,017 | Self-identify as: American Indian or Alaska Native | 0 = No; 1 = Yes |
| 136 | `race_asian_12m` | float64 | 19,017 | Self-identify as: asian | 0 = No; 1 = Yes |
| 137 | `race_pacific_12m` | float64 | 19,017 | Self-identify as: native hawaiian or pacific islander (12m survey) | 0 = No; 1 = Yes |
| 138 | `race_other_qn_12m` | float64 | 19,017 | Self-identify as: other race | 0 = No; 1 = Yes |
| 139 | `edu_12m` | float64 | 18,403 | Highest level of education completed | 1 = less than hs; 2 = hs diploma or GED; 3 = vocational or 2-year degree; 4 = 4-year degree |
| 140 | `live_partner_12m` | float64 | 19,015 | Live with partner | 0 = No; 1 = Yes |
| 141 | `live_alone_12m` | float64 | 19,015 | Live alone | 0 = No; 1 = Yes |
| 142 | `live_parents_12m` | float64 | 19,017 | Live with parents | 0 = No; 1 = Yes |
| 143 | `live_relatives_12m` | float64 | 19,017 | Live with other relatives (non-spouse/partner, non-parents) including children | 0 = No; 1 = Yes |
| 144 | `live_friends_12m` | float64 | 19,017 | Live with friends or roommates | 0 = No; 1 = Yes |
| 145 | `live_other_12m` | float64 | 19,017 | Other living arrangement | 0 = No; 1 = Yes |
| 146 | `hhsize_12m` | float32 | 18,012 | Household Size (adults and children) |  |
| 147 | `num19_12m` | float32 | 18,169 | Number of family members under 19 living in house |  |
| 148 | `needmet_med_cor_12m` | float64 | 18,362 | Got all needed medical care in last 6 months, or no med care needed (corrected) | 0 = No; 1 = Yes |
| 149 | `needmet_rx_cor_12m` | float64 | 18,287 | Got all needed prescriptions in last 6 months, or no rx needed (corrected) | 0 = No; 1 = Yes |
| 150 | `needmet_dent_cor_12m` | float64 | 18,523 | Got all needed dental care in last 6 months, or no dental care needed (corrected | 0 = No; 1 = Yes |

## `oregonhie_inperson_vars.csv`

Source file: `oregon_puf/OHIE_Public_Use_Files/OHIE_Data/oregonhie_inperson_vars.dta`. Training rows: 16,466.

| # | Column | Stored type | Present | Label in the file | Codes |
|---|---|---|---|---|---|
| 1 | `person_id` | float32 | 16,466 | Scrambled individual identifier |  |
| 2 | `in_data_inp` | float32 | 16,466 | Is in inperson fielding sample | 1 = Yes |
| 3 | `sample_resp_inp` | float32 | 16,466 | Responded to in-person survey | 1 = Respondent; 0 = Non Respondent |
| 4 | `weight_total_inp` | float32 | 16,466 | Total weight in inperson survey (study end date: OCT 13, 2010) |  |
| 5 | `dt_release_inp` | float32 | 13,595 | Date released into fielding |  |
| 6 | `dt_completed_inp` | float64 | 9,732 | Date interview was completed |  |
| 7 | `interview_location_inp` | float64 | 9,732 | Interview location | 1 = 1: Portland East; 2 = 2: Portland West; 3 = 3: SP's Home; 4 = 4: Portland South |
| 8 | `interviewer_inp` | float64 | 9,728 | Interviewer Number |  |
| 9 | `scale_id_inp` | float64 | 9,713 | ID of scale used to measure weight | 1 = MW102; 2 = MW103; 3 = MW202; 4 = MW203; 5 = MW302; 6 = MW303; 7 = MW402; 8 = MW403; 9 = MW502; 10 = MW503; 11 = MW603; 12 = MW703; ... (43 codes in all) |
| 10 | `stadio_id_inp` | float64 | 9,717 | ID of stadiometer used to measure height | 1 = MW102; 2 = MW103; 3 = MW105; 4 = MW202; 5 = MW203; 6 = MW302; 7 = MW303; 8 = MW402; 9 = MW403; 10 = MW502; 11 = MW503; 12 = MW605; ... (43 codes in all) |
| 11 | `omron_id_inp` | float64 | 9,703 | ID of equipment used to measure blood pressure | 1 = MW102; 2 = MW104; 3 = MW204; 4 = MW304; 5 = MW404; 6 = MW504; 7 = MW602; 8 = MW702; 9 = MW802; 10 = MW902; 11 = Other; 12 = PK101; ... (41 codes in all) |
| 12 | `language_inp` | float64 | 9,732 | Language of survey | 0 = English; 1 = Spanish |
| 13 | `interpreter_inp` | float64 | 9,142 | Interpreter present during interview | 1 = Yes; 0 = No |
| 14 | `gender_inp` | float64 | 9,732 | Gender - inperson survey | 0 = Male; 1 = Female; 2 = Transgender: M to F; 3 = Transgender F to M |
| 15 | `age_inp` | float64 | 9,732 | Age - inperson survey |  |
| 16 | `health_last12_inp` | float64 | 9,728 | General health in last 12 months | 1 = 1: Very poor; 2 = 2: Poor; 3 = 3: Fair; 4 = 4: Good; 5 = 5: Very good; 6 = 6: Excellent |
| 17 | `health_change_inp` | float64 | 9,729 | Health status compared to 12 months ago | 0 = 0: Better; 1 = 1: Worse; 2 = 2: About the same |
| 18 | `sf4_inp` | float64 | 9,729 | Level of bodily pain, last 4 weeks | 0 = 0: None; 1 = 1: Very mild; 2 = 2: Mild; 3 = 3: Moderate; 4 = 4: Severe; 5 = 5: Very severe |
| 19 | `ast_dx_pre_lottery_inp` | float32 | 9,732 | Diagnosed with asthma before the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 20 | `dia_dx_pre_lottery_inp` | float32 | 9,732 | Diagnosed with diabetes before the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 21 | `hbp_dx_pre_lottery_inp` | float32 | 9,732 | Diagnosed with hypertension before the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 22 | `chl_dx_pre_lottery_inp` | float32 | 9,732 | Diagnosed with high cholesterol before the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 23 | `ami_dx_pre_lottery_inp` | float32 | 9,732 | Diagnosed with heart attack before the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 24 | `chf_dx_pre_lottery_inp` | float32 | 9,732 | Diagnosed with congestive heart failure before the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 25 | `emp_dx_pre_lottery_inp` | float32 | 9,732 | Diagnosed with emphysema/COPD before the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 26 | `kid_dx_pre_lottery_inp` | float32 | 9,732 | Diagnosed with kidney failure before the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 27 | `cancer_dx_pre_lottery_inp` | float32 | 9,732 | Diagnosed with cancer before the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 28 | `dep_dx_pre_lottery_inp` | float32 | 9,732 | Diagnosed with depression before the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 29 | `dia_dx_post_lottery_inp` | float32 | 9,699 | Diagnosed with diabetes after the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 30 | `hbp_dx_post_lottery_inp` | float32 | 9,512 | Diagnosed with hypertension after the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 31 | `chl_dx_post_lottery_inp` | float32 | 9,468 | Diagnosed with high cholesterol after the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 32 | `dep_dx_post_lottery_inp` | float32 | 9,621 | Diagnosed with depression after the lottery (March 10th, 2008) | 1 = Yes; 0 = No |
| 33 | `happiness_inp` | float32 | 9,715 | Happiness | 0 = 0: Very happy; 1 = 1: Pretty happy; 2 = 2: Not too happy |
| 34 | `phqtot_inp` | float32 | 9,677 | PHQ total severity score |  |
| 35 | `pcs8_score_inp` | float32 | 9,710 | SF-8 physical component score |  |
| 36 | `mcs8_score_inp` | float32 | 9,710 | SF-8 mental component score |  |
| 37 | `usual_clinic_inp` | float32 | 9,724 | Indicated that usual place of care is a doctor's office | 1 = Yes; 0 = No |
| 38 | `needmet_med_inp` | float32 | 9,723 | Got all needed medical care (see codebook) | 1 = Yes; 0 = No |
| 39 | `needmet_ment_inp` | float32 | 9,706 | Got all needed mental health care (see codebook) | 1 = Yes; 0 = No |
| 40 | `needmet_rx_inp` | float32 | 9,724 | Got all needed prescription medications (see codebook) | 1 = Yes; 0 = No |
| 41 | `med_qual_inp` | float32 | 9,665 | Quality of medical care | 0 = 0: No Care; 1 = 1: Poor; 2 = 2: Fair; 3 = 3: Good; 4 = 4: Very Good; 5 = 5: Excellent |
| 42 | `chl_chk_inp` | float32 | 9,065 | Had cholesterol checked in the last 12 months | 1 = Yes; 0 = No |
| 43 | `pap_chk_inp` | float32 | 5,339 | Had a pap smear in the last 12 months (if female) | 1 = Yes; 0 = No |
| 44 | `mam_chk_inp` | float32 | 2,702 | Had a mammogram in the last 12 months (if female and aged 40+) | 1 = Yes; 0 = No |
| 45 | `fobt_chk_inp` | float32 | 2,654 | Had blood stool test in the last 12 months (if aged 50+) | 1 = Yes; 0 = No |
| 46 | `col_chk_inp` | float32 | 2,656 | Had colonoscopy in the last 12 months (if aged 50+) | 1 = Yes; 0 = No |
| 47 | `psa_chk_inp` | float32 | 1,097 | Had a blood test for prostate cancer in last 12 months (if male and aged 50+) | 1 = Yes; 0 = No |
| 48 | `did_flu_inp` | float32 | 2,661 | Had a flu shot in the last 12 months (if aged 50+) | 1 = Yes; 0 = No |
| 49 | `smk_curr_inp` | float32 | 9,731 | Current smoking | 0 = 0: Every day; 1 = 1: Some days; 2 = 2: Not at all |
| 50 | `cvd_risk_point_inp` | float32 | 7,494 | Cardiovascular Risk, Framingham risk score |  |
| 51 | `doc_num_incl_probe_inp` | float32 | 9,715 | Number of doctor visits in the past 12 months |  |
| 52 | `doc_any_incl_probe_inp` | float32 | 9,715 | Any doctor visits in the past 12 months | 1 = Yes; 0 = No |
| 53 | `ed_num_incl_probe_inp` | float32 | 9,715 | Number of ER visits in the past 12 months |  |
| 54 | `ed_any_incl_probe_inp` | float32 | 9,715 | Any ED visits in the past 12 months | 1 = Yes; 0 = No |
| 55 | `surg_num_incl_probe_inp` | float32 | 9,714 | Number of outpatient surgery visits in the past 12 months |  |
| 56 | `surg_any_incl_probe_inp` | float32 | 9,714 | Any ED visits in the past 12 months | 1 = Yes; 0 = No |
| 57 | `hosp_num_incl_probe_inp` | float32 | 9,716 | Number of hospitalizations in the past 12 months |  |
| 58 | `hosp_any_incl_probe_inp` | float32 | 9,716 | Any hospitalizations in the past 12 months | 1 = Yes; 0 = No |
| 59 | `tot_med_spend_other_inp` | float32 | 9,698 | Total medical spending |  |
| 60 | `any_oop_spending_inp` | float32 | 9,705 | Any out of pocket medical spending | 1 = Yes; 0 = No |
| 61 | `catastrophic_exp_inp` | float32 | 9,391 | Catastrophic exp: tot spending > 30% hh income | 1 = Yes; 0 = No |
| 62 | `ins_any_inp` | float64 | 9,716 | Has any medical insurance at time of interview | 1 = Yes; 0 = No |
| 63 | `ins_ohp_inp` | float64 | 9,716 | Has OHP insurance | 1 = Yes; 0 = No |
| 64 | `ins_private_inp` | float32 | 9,716 | Has private insurance (either employer provided or privately purchased) | 1 = Yes; 0 = No |
| 65 | `owe_inp` | float64 | 9,640 | Currently owe money for health care expenses | 1 = Yes; 0 = No |
| 66 | `borrow_inp` | float64 | 9,723 | Last 12 months, borrowed money/skipped other bills to pay health care bills | 1 = Yes; 0 = No |
| 67 | `edu_inp` | float64 | 9,729 | Education: highest completed | 1 = Less than HS; 2 = HS diploma or GED; 3 = Post HS, not 4-year; 4 = 4 year degree or more |
| 68 | `hispanic_inp` | float64 | 9,715 | Hispanic/Latino | 1 = Yes; 0 = No |
| 69 | `race_white_inp` | float32 | 9,702 | Race/Ethnicity is White | 1 = Yes; 0 = No |
| 70 | `race_black_inp` | float32 | 9,702 | Race/Ethnicity is Black | 1 = Yes; 0 = No |
| 71 | `race_nwother_inp` | float32 | 9,702 | Race/Ethnicity is Non-White Other | 1 = Yes; 0 = No |
| 72 | `a1c_inp` | float32 | 9,659 | Hemoglobin A1C (dried blood spot test) |  |
| 73 | `hdl_inp` | float32 | 9,681 | HDL cholesterol (dried blood spot test) |  |
| 74 | `chl_inp` | float32 | 9,683 | Total cholesterol (dried blood spot test) |  |
| 75 | `bmi_inp` | float32 | 9,684 | Body Mass Index |  |
| 76 | `bp_sar_inp` | float64 | 9,702 | Systolic blood pressure, average of three consecutive readings |  |
| 77 | `bp_dar_inp` | float64 | 9,702 | Diastolic blood pressure, average of three consecutive readings |  |
| 78 | `has_bp_inp` | float32 | 9,732 | Has blood pressure measurement | 1 = Yes; 0 = No |
| 79 | `has_waist_inp` | float32 | 9,732 | Has waist circumference measurement | 1 = Yes; 0 = No |
| 80 | `has_hght_wght_inp` | float32 | 9,732 | Has height and weight measurement | 1 = Yes; 0 = No |
| 81 | `has_dbs_inp` | float32 | 9,732 | Has dried blood spots measurement | 1 = Yes; 0 = No |
| 82 | `has_all_dbs_inp` | float32 | 9,732 | Has all dried blood spots measurements | 1 = Yes; 0 = No |
| 83 | `rx_any_mod_inp` | float32 | 9,730 | Currently taking any prescription medications (modified, see codebook) | 1 = Yes; 0 = No |
| 84 | `rx_num_mod_inp` | float32 | 9,484 | Number of prescription medications currently taking (modified, see codebook) |  |
| 85 | `hbp_diure_med_inp` | float32 | 9,732 | Taking any medication for high blood pressure (ETC code) | 1 = Yes; 0 = No |
| 86 | `antihyperlip_med_inp` | float32 | 9,732 | Taking at least one high cholesterol medication (ETC code) | 1 = Yes; 0 = No |
| 87 | `diabetes_med_inp` | float32 | 9,732 | Taking at least one diabetes medication (ETC code) | 1 = Yes; 0 = No |
| 88 | `antidep_med_inp` | float32 | 9,732 | Taking at least one antidepressant (ETC code) | 1 = Yes; 0 = No |
| 89 | `meds_miss_inp` | float64 | 9,732 | Medication missing completely | 1 = Yes; 0 = No |

## `oregonhie_ed_vars.csv`

Source file: `oregon_puf/OHIE_Public_Use_Files/OHIE_Data/oregonhie_ed_vars.dta`. Training rows: 19,675.

| # | Column | Stored type | Present | Label in the file | Codes |
|---|---|---|---|---|---|
| 1 | `person_id` | float32 | 19,675 | Scrambled individual identifier |  |
| 2 | `sample_ed` | float32 | 19,675 | Individual residing in a zip code included in the ED study |  |
| 3 | `any_visit_pre_ed` | float32 | 19,675 | Any ED visit, pre-randomization | 1 = Yes; 0 = No |
| 4 | `any_visit_ed` | float32 | 19,675 | Any ED visit in the study period | 1 = Yes; 0 = No |
| 5 | `num_visit_pre_cens_ed` | float32 | 19,664 | Number of of ED visits, pre-randomization (Censored) |  |
| 6 | `num_visit_cens_ed` | float32 | 19,653 | Number of ED visits in the study period (Censored) |  |
| 7 | `any_hosp_pre_ed` | float32 | 19,675 | Any ED visit resulting in a hospitalization, pre-randomization | 1 = Yes; 0 = No |
| 8 | `any_hosp_ed` | float32 | 19,675 | Any ED visit resulting in a hospitalization in the study period | 1 = Yes; 0 = No |
| 9 | `num_hosp_pre_cens_ed` | float32 | 19,673 | Number of ED visits resulting in a hospitalization, pre-randomization (Censored) |  |
| 10 | `num_hosp_cens_ed` | float32 | 19,673 | Number of ED visits resulting in a hospitalization in the study period (Censored |  |
| 11 | `any_out_pre_ed` | float32 | 19,675 | Any Outpatient ED visit, pre-randomization | 1 = Yes; 0 = No |
| 12 | `any_out_ed` | float32 | 19,675 | Any Outpatient ED visit in the study period | 1 = Yes; 0 = No |
| 13 | `num_out_pre_cens_ed` | float32 | 19,664 | Number of Outpatient ED visits, pre-randomization (Censored) |  |
| 14 | `num_out_cens_ed` | float32 | 19,654 | Number of Outpatient ED visits in the study period (Censored) |  |
| 15 | `any_on_pre_ed` | float32 | 19,675 | Any weekday daytime ED visit, pre-randomization | 1 = Yes; 0 = No |
| 16 | `any_on_ed` | float32 | 19,675 | Any weekday daytime ED visit in the study period | 1 = Yes; 0 = No |
| 17 | `num_on_pre_cens_ed` | float32 | 19,668 | Number of weekday daytime ED visits, pre-randomization (Censored) |  |
| 18 | `num_on_cens_ed` | float32 | 19,659 | Number of weekday daytime ED visits in the study period (Censored) |  |
| 19 | `any_off_pre_ed` | float32 | 19,675 | Any weekend or nighttime ED visits, prerandomization | 1 = Yes; 0 = No |
| 20 | `any_off_ed` | float32 | 19,675 | Any weekend or nighttime ED visit in the study period | 1 = Yes; 0 = No |
| 21 | `num_off_pre_cens_ed` | float32 | 19,666 | Number of weekend or nighttime ED visits, pre-randomization (Censored) |  |
| 22 | `num_off_cens_ed` | float32 | 19,665 | Number of weekend or nighttime ED visits in the study period (Censored) |  |
| 23 | `num_edcnnp_pre_ed` | float32 | 19,667 | Number of emergent, non-preventable ED visits, pre-randomization (see codebook) |  |
| 24 | `num_edcnnp_ed` | float32 | 19,666 | Number of emergent, non-preventable ED visits in the study period (see codebook) |  |
| 25 | `num_edcnpa_pre_ed` | float32 | 19,672 | Number of emergent, preventable ED visits, pre-randomization (see codebook) |  |
| 26 | `num_edcnpa_ed` | float32 | 19,672 | Number of emergent, preventable ED visits in the study period (see codebook) |  |
| 27 | `num_epct_pre_ed` | float32 | 19,665 | Number of primary care treatable ED visits, pre-randomization (see codebook) |  |
| 28 | `num_epct_ed` | float32 | 19,657 | Number of primary care treatable ED visits in the study period (see codebook) |  |
| 29 | `num_ne_pre_ed` | float32 | 19,668 | Number of non-emergent ED visits, pre-randomization(see codebook) |  |
| 30 | `num_ne_ed` | float32 | 19,663 | Number of non-emergent ED visits in the study period (see codebook) |  |
| 31 | `num_unclas_pre_ed` | float32 | 19,671 | Number of of unclassified ED visits, pre-randomization (see codebook) |  |
| 32 | `num_unclas_ed` | float32 | 19,671 | Number of of unclassified ED visits in the study period (see codebook) |  |
| 33 | `any_acsc_pre_ed` | float32 | 19,675 | Any ambulatory case sensitive ED visit, pre-randomization | 1 = Yes; 0 = No |
| 34 | `any_acsc_ed` | float32 | 19,675 | Any ambulatory case sensitive ED visit in the study period | 1 = Yes; 0 = No |
| 35 | `num_acsc_pre_cens_ed` | float32 | 19,673 | Number of of unclassified ED visits, pre-randomization (Censored) |  |
| 36 | `num_acsc_cens_ed` | float32 | 19,673 | Number of ambulatory case sensitive ED visits in the study period (Censored) |  |
| 37 | `any_chron_pre_ed` | float32 | 19,675 | Any ED visit for chronic condition, pre-randomization | 1 = Yes; 0 = No |
| 38 | `any_chron_ed` | float32 | 19,675 | Any ED visit for chronic condition, study period | 1 = Yes; 0 = No |
| 39 | `num_chron_pre_cens_ed` | float32 | 19,672 | Num. of ED visits for chronic conditions, pre-randomization (Censored) |  |
| 40 | `num_chron_cens_ed` | float32 | 19,672 | Number of ED visits for chronic conditions, study period (Censored) |  |
| 41 | `any_inj_pre_ed` | float32 | 19,675 | Any ED visit for injury, pre-randomization | 1 = Yes; 0 = No |
| 42 | `any_inj_ed` | float32 | 19,675 | Any ED visit for injury in the study period | 1 = Yes; 0 = No |
| 43 | `num_inj_pre_cens_ed` | float32 | 19,669 | Number of ED visits for injury, pre-randomization (Censored) |  |
| 44 | `num_inj_cens_ed` | float32 | 19,668 | Number of ED visits for injury in the study period (Censored) |  |
| 45 | `any_skin_pre_ed` | float32 | 19,675 | Any ED visit for skin conditions, pre-randomization | 1 = Yes; 0 = No |
| 46 | `any_skin_ed` | float32 | 19,675 | Any ED visit for skin conditions in the study period | 1 = Yes; 0 = No |
| 47 | `num_skin_pre_cens_ed` | float32 | 19,675 | Number of ED visits for skin conditions, pre-randomization (Censored) |  |
| 48 | `num_skin_cens_ed` | float32 | 19,674 | Number of ED visits for skin conditions in the study period (Censored) |  |
| 49 | `any_abdo_pre_ed` | float32 | 19,675 | Any ED visit for abdominal pain, pre-randomization | 1 = Yes; 0 = No |
| 50 | `any_abdo_ed` | float32 | 19,675 | Any ED visit for abdominal pain the study period | 1 = Yes; 0 = No |
| 51 | `num_abdo_pre_cens_ed` | float32 | 19,673 | Number of ED visits for abdominal pain, pre-randomization (Censored) |  |
| 52 | `num_abdo_cens_ed` | float32 | 19,674 | Number of ED visits for abdominal pain the study period (Censored) |  |
| 53 | `any_back_pre_ed` | float32 | 19,675 | Any ED visit for back pain, pre-randomization | 1 = Yes; 0 = No |
| 54 | `any_back_ed` | float32 | 19,675 | Any ED visit for back pain the study period | 1 = Yes; 0 = No |
| 55 | `num_back_pre_cens_ed` | float32 | 19,675 | Number of ED visits for back pain, pre-randomization (Censored) |  |
| 56 | `num_back_cens_ed` | float32 | 19,673 | Number of ED visits for back pain the study period (Censored) |  |
| 57 | `any_heart_pre_ed` | float32 | 19,675 | Any ED visit for chest pain, pre-randomization | 1 = Yes; 0 = No |
| 58 | `any_heart_ed` | float32 | 19,675 | Any ED visit for chest pain the study period | 1 = Yes; 0 = No |
| 59 | `num_heart_pre_cens_ed` | float32 | 19,675 | Number of ED visits for chest pain, pre-randomization (Censored) |  |
| 60 | `num_heart_cens_ed` | float32 | 19,672 | Number of ED visits for chest pain the study period (Censored) |  |
| 61 | `any_head_pre_ed` | float32 | 19,675 | Any ED visit for headache, pre-randomization | 1 = Yes; 0 = No |
| 62 | `any_head_ed` | float32 | 19,675 | Any ED visit for headache the study period | 1 = Yes; 0 = No |
| 63 | `num_head_pre_cens_ed` | float32 | 19,674 | Number of ED visits for headache, pre-randomization (Censored) |  |
| 64 | `num_head_cens_ed` | float32 | 19,674 | Number of ED visits for headache the study period (Censored) |  |
| 65 | `any_depres_pre_ed` | float32 | 19,675 | Any ED visit for mood disorders, pre-randomization | 1 = Yes; 0 = No |
| 66 | `any_depres_ed` | float32 | 19,675 | Any ED visit for mood disorders in the study period | 1 = Yes; 0 = No |
| 67 | `num_depres_pre_cens_ed` | float32 | 19,675 | Number of ED visits for mood disorders, pre-randomization (Censored) |  |
| 68 | `num_depres_cens_ed` | float32 | 19,675 | Number of ED visits for mood disorders in the study period (Censored) |  |
| 69 | `any_psysub_pre_ed` | float32 | 19,675 | Any ED visit for psych conditions/substance abuse, pre-randomization | 1 = Yes; 0 = No |
| 70 | `any_psysub_ed` | float32 | 19,675 | Any ED visit for psych conditions/substance abuse in the study period | 1 = Yes; 0 = No |
| 71 | `num_psysub_pre_cens_ed` | float32 | 19,675 | Number of ED visits for psych conditions/substance abuse, pre-randomization (Cen |  |
| 72 | `num_psysub_cens_ed` | float32 | 19,675 | Number of ED visits for psych conditions/substance abuse in the study period (Ce |  |
| 73 | `any_mail_match_ed` | float32 | 5,816 | Any ED visit in 6 months prior to the 12m survey date (ED Data) |  |
| 74 | `num_mail_match_ed` | float32 | 5,814 | Number of ED visits in 6 mos prior to 12m survey response (ED data) |  |
| 75 | `any_inp_match_ed` | float32 | 8,083 | Any ED visit in 12 months prior to inperson survey response (ED Data) |  |
| 76 | `num_inp_match_ed` | float32 | 8,079 | Number of ED visits in 12 months prior to inperson survey response (ED Data) |  |
| 77 | `charg_tot_pre_ed` | float32 | 19,668 | Sum of total charges, pre-randomization |  |
| 78 | `charg_tot_ed` | float32 | 19,663 | Sum of total charges in the study period |  |
| 79 | `ed_charg_tot_pre_ed` | float32 | 19,661 | Sum of total ED charges, pre-randomization |  |
| 80 | `ed_charg_tot_ed` | float32 | 19,659 | Sum of total ED charges in the study period |  |
| 81 | `any_hiun_pre_ed` | float32 | 19,675 | Any ED visit to a high uninsured volume hospital, pre-randomization | 1 = Yes; 0 = No |
| 82 | `any_hiun_ed` | float32 | 19,675 | Any ED visit to a high uninsured volume hospital in the study period | 1 = Yes; 0 = No |
| 83 | `num_hiun_pre_cens_ed` | float32 | 19,666 | Num ED visits to a high uninsured volume hospital, pre-randomization (Censored) |  |
| 84 | `num_hiun_cens_ed` | float32 | 19,657 | Number of ED visits to a high uninsured volume hospital in the study period (Cen |  |
| 85 | `any_loun_pre_ed` | float32 | 19,675 | Any ED visit to a low uninsured volume hospital, pre-randomization | 1 = Yes; 0 = No |
| 86 | `any_loun_ed` | float32 | 19,675 | Any ED visit to a low uninsured volume hospital in the study period | 1 = Yes; 0 = No |
| 87 | `num_loun_pre_cens_ed` | float32 | 19,673 | Num ED visits to a low uninsured volume hospital, pre-randomization (Censored) |  |
| 88 | `num_loun_cens_ed` | float32 | 19,673 | Number of ED visits to a low uninsured volume hospital in the study period (Cens |  |

## `oregonhie_patterns_vars.csv`

Source file: `oregon_puf/OHIE_Public_Use_Files/OHIE_Data/oregonhie_patterns_vars.dta`. Training rows: 19,675.

| # | Column | Stored type | Present | Label in the file | Codes |
|---|---|---|---|---|---|
| 1 | `person_id` | float32 | 19,675 | Scrambled individual identifier |  |
| 2 | `household_id` | float32 | 19,675 | Scrambled household identifier |  |
| 3 | `any_visit_180p_180` | float32 | 19,675 | Any ED visit in days 1 to 180 after lottery notification (ED Data) | 1 = Yes; 0 = No |
| 4 | `any_visit_180p_360` | float32 | 19,675 | Any ED visit in days 181 to 360 after lottery notification (ED Data) | 1 = Yes; 0 = No |
| 5 | `any_visit_180p_540` | float32 | 19,675 | Any ED visit in days 361 to 540 after lottery notification (ED Data) | 1 = Yes; 0 = No |
| 6 | `any_visit_180p_720` | float32 | 19,675 | Any ED visit in days 541 to 720 after lottery notification (ED Data) | 1 = Yes; 0 = No |
| 7 | `preperiod_any_visits` | float32 | 19,675 | Any ED visit prior to the first lottery draw (ED Data) | 1 = Yes; 0 = No |
| 8 | `medicaid_all_180p_period_180` | float32 | 19,675 | Ever enrolled in Medicaid in days 1 to 180 after lottery notification | 1 = Yes; 0 = No |
| 9 | `medicaid_all_180p_period_360` | float32 | 19,675 | Ever enrolled in Medicaid in days 181 to 360 after lottery notification | 1 = Yes; 0 = No |
| 10 | `medicaid_all_180p_period_540` | float32 | 19,675 | Ever enrolled in Medicaid in days 361 to 540 after lottery notification | 1 = Yes; 0 = No |
| 11 | `medicaid_all_180p_period_720` | float32 | 19,675 | Ever enrolled in Medicaid in days 541 to 720 after lottery notification | 1 = Yes; 0 = No |
| 12 | `draw_lottery` | float32 | 19,675 | Lottery draw for those selected, 'matched' draw for those not (see User Guide) |  |
| 13 | `visit_dt_max` | float32 | 19,675 | Latest visit date observed in the visit-level ED data (not individual-specific) |  |
| 14 | `visit_dt_min` | float32 | 19,675 | Earliest visit date observed in the visit-level ED data (not individual-specific |  |
| 15 | `weight_720days` | float32 | 19,675 | Weight at 720 days after lottery notification |  |
| 16 | `weight_540days` | float32 | 19,675 | Weight at 540 days after lottery notification |  |
| 17 | `weight_360days` | float32 | 19,675 | Weight at 360 days after lottery notification |  |
| 18 | `weight_180days` | float32 | 19,675 | Weight at 180 days after lottery notification |  |
| 19 | `treatment` | int8 | 19,675 | Treatment | 0 = Not selected; 1 = Selected |
| 20 | `numhh_list` | int8 | 19,675 | Number of people in household on lottery list | 1 = signed self up; 2 = signed self up + 1 additional person; 3 = signed self up + 2 additional people |
| 21 | `dt_notify_treat` | float64 | 7,604 | Date notified of selection - only defined for the treatment group |  |
| 22 | `birthyear_list` | int16 | 19,675 | Birth year: lottery list data |  |
| 23 | `female_list` | int8 | 19,675 | Female: lottery list data | 0 = 0: Male; 1 = 1: Female |
| 24 | `english_list` | int8 | 19,675 | Individual requested english-language materials: lottery list data | 1 = Requested English materials; 0 = Requested materials in language other than english |
| 25 | `have_phone_list` | int8 | 19,675 | Gave a phone number on lottery sign up: lottery list data | 0 = Did NOT give phone number; 1 = Gave Phone Number |
| 26 | `pobox_list` | int8 | 19,675 | Gave a PO Box as an address: lottery list data | 0 = 0: Not POBOX; 1 = 1: POBOX |
| 27 | `first_day_list` | int8 | 19,675 | Signed up for lottery list on first day: lottery list data | 0 = Did NOT sign up for lottery list on first day; 1 = Signed up for lottery list on first day |
| 28 | `self_list` | int8 | 19,675 | Individual signed him or herself up for the lottery list | 1 = Signed self up; 0 = Did NOT sign self up |
| 29 | `ohp_all_ever_inperson` | int8 | 19,675 | Ever enrolled in Medicaid from 10mar2008 until in-person interview date | 0 = NOT enrolled; 1 = Enrolled |
| 30 | `dt_completed_inp` | float64 | 8,083 | Date interview was completed (In-person Survey) |  |
| 31 | `weight_total_inp` | float32 | 13,556 | Total weight in inperson survey (study end date: OCT 13, 2010) (Inperson Survey) |  |
| 32 | `sample_inp_resp` | float32 | 13,556 | Responded to in-person survey (In-person Survey) | 1 = Respondent; 0 = Non Respondent |
| 33 | `doc_any_incl_probe_inp` | float32 | 8,068 | Any doctor visits in the past 12 months (In-person Survey) | 1 = Yes; 0 = No |
| 34 | `ed_any_incl_probe_inp` | float32 | 8,068 | Any ED visits in the past 12 months (In-person Survey) | 1 = Yes; 0 = No |
| 35 | `any_inp_match_ed` | float32 | 8,083 | Any ED visit in 12 months prior to inperson survey response (ED Data) | 1 = Yes; 0 = No |

## `oregon_voting_vars.csv`

Source file: `oregon_puf/OHIE_Public_Use_Files/OHIE_QJPS_Voting_Replication_Data_Code/Data/oregon_voting_vars.dta`. Training rows: 59,937.

| # | Column | Stored type | Present | Label in the file | Codes |
|---|---|---|---|---|---|
| 1 | `person_id` | float32 | 59,937 | Scrambled individual identifier |  |
| 2 | `household_id` | float32 | 59,937 | Scrambled household identifier |  |
| 3 | `party_code_1` | str | 34,593 | Party code - data pull 1 |  |
| 4 | `status_code_1` | str | 34,593 | Status: active/inactive - data pull 1 |  |
| 5 | `election_6_1_2010_1` | float64 | 1 | Voted in election_6_1_2010 (1=Yes, 0=No) Data pull 1 |  |
| 6 | `election_5_18_2010_1` | float64 | 25,161 | Voted in election_5_18_2010 (1=Yes, 0=No) Data pull 1 |  |
| 7 | `election_3_9_2010_1` | float64 | 911 | Voted in election_3_9_2010 (1=Yes, 0=No) Data pull 1 |  |
| 8 | `election_1_26_2010_1` | float64 | 25,552 | Voted in election_1_26_2010 (1=Yes, 0=No) Data pull 1 |  |
| 9 | `election_12_29_2009_1` | float64 | 11 | Voted in election_12_29_2009 (1=Yes, 0=No) Data pull 1 |  |
| 10 | `election_12_15_2009_1` | float64 | 0 | Voted in election_12_15_2009 (1=Yes, 0=No) Data pull 1 |  |
| 11 | `election_12_8_2009_1` | float64 | 56 | Voted in election_12_8_2009 (1=Yes, 0=No) Data pull 1 |  |
| 12 | `election_11_17_2009_1` | float64 | 17 | Voted in election_11_17_2009 (1=Yes, 0=No) Data pull 1 |  |
| 13 | `election_11_4_2009_1` | float64 | 58 | Voted in election_11_4_2009 (1=Yes, 0=No) Data pull 1 |  |
| 14 | `election_11_3_2009_1` | float64 | 4,653 | Voted in election_11_3_2009 (1=Yes, 0=No) Data pull 1 |  |
| 15 | `election_10_27_2009_1` | float64 | 241 | Voted in election_10_27_2009 (1=Yes, 0=No) Data pull 1 |  |
| 16 | `election_10_13_2009_1` | float64 | 2 | Voted in election_10_13_2009 (1=Yes, 0=No) Data pull 1 |  |
| 17 | `election_9_29_2009_1` | float64 | 2 | Voted in election_9_29_2009 (1=Yes, 0=No) Data pull 1 |  |
| 18 | `election_9_15_2009_1` | float64 | 521 | Voted in election_9_15_2009 (1=Yes, 0=No) Data pull 1 |  |
| 19 | `election_8_11_2009_1` | float64 | 1 | Voted in election_8_11_2009 (1=Yes, 0=No) Data pull 1 |  |
| 20 | `election_6_23_2009_1` | float64 | 29 | Voted in election_6_23_2009 (1=Yes, 0=No) Data pull 1 |  |
| 21 | `election_5_19_2009_1` | float64 | 26,980 | Voted in election_5_19_2009 (1=Yes, 0=No) Data pull 1 |  |
| 22 | `election_5_5_2009_1` | float64 | 714 | Voted in election_5_5_2009 (1=Yes, 0=No) Data pull 1 |  |
| 23 | `election_3_10_2009_1` | float64 | 1,259 | Voted in election_3_10_2009 (1=Yes, 0=No) Data pull 1 |  |
| 24 | `election_11_18_2008_1` | float64 | 18 | Voted in election_11_18_2008 (1=Yes, 0=No) Data pull 1 |  |
| 25 | `election_11_4_2008_1` | float64 | 28,225 | Voted in election_11_4_2008 (1=Yes, 0=No) Data pull 1 |  |
| 26 | `election_10_7_2008_1` | float64 | 196 | Voted in election_10_7_2008 (1=Yes, 0=No) Data pull 1 |  |
| 27 | `election_9_16_2008_1` | float64 | 359 | Voted in election_9_16_2008 (1=Yes, 0=No) Data pull 1 |  |
| 28 | `election_7_15_2008_1` | float64 | 11 | Voted in election_7_15_2008 (1=Yes, 0=No) Data pull 1 |  |
| 29 | `election_5_27_2008_1` | float64 | 95 | Voted in election_5_27_2008 (1=Yes, 0=No) Data pull 1 |  |
| 30 | `score_1` | float32 | 34,593 | Match score - data pull 1 |  |
| 31 | `district_1` | float32 | 34,593 | Congressional district - data pull 1 |  |
| 32 | `data_pull_1` | float32 | 38,242 | In data pull 1 (2010 Voter Data) |  |
| 33 | `registration_date_2` | float32 | 32,633 | Registration date - data pull 2 |  |
| 34 | `status_code_2` | str | 32,634 | Status: active/inactive - data pull 2 |  |
| 35 | `party_code_2` | str | 32,634 | Party code - data pull 2 |  |
| 36 | `election_5_21_2013_2` | float64 | 20,867 | Voted in election_5_21_2013 (1=Yes, 0=No) Data pull 2 |  |
| 37 | `election_11_6_2012_2` | float64 | 25,111 | Voted in election_11_6_2012 (1=Yes, 0=No) Data pull 2 |  |
| 38 | `election_5_15_2012_2` | float64 | 22,921 | Voted in election_5_15_2012 (1=Yes, 0=No) Data pull 2 |  |
| 39 | `election_1_31_2012_2` | float64 | 3,283 | Voted in election_1_31_2012 (1=Yes, 0=No) Data pull 2 |  |
| 40 | `election_11_8_2011_2` | float64 | 2,427 | Voted in election_11_8_2011 (1=Yes, 0=No) Data pull 2 |  |
| 41 | `election_5_17_2011_2` | float64 | 23,540 | Voted in election_5_17_2011 (1=Yes, 0=No) Data pull 2 |  |
| 42 | `election_11_2_2010_2` | float64 | 24,212 | Voted in election_11_2_2010 (1=Yes, 0=No) Data pull 2 |  |
| 43 | `election_5_18_2010_2` | float64 | 23,862 | Voted in election_5_18_2010 (1=Yes, 0=No) Data pull 2 |  |
| 44 | `election_1_26_2010_2` | float64 | 24,124 | Voted in election_1_26_2010 (1=Yes, 0=No) Data pull 2 |  |
| 45 | `election_11_4_2009_2` | float64 | 54 | Voted in election_11_4_2009 (1=Yes, 0=No) Data pull 2 |  |
| 46 | `election_5_19_2009_2` | float64 | 25,116 | Voted in election_5_19_2009 (1=Yes, 0=No) Data pull 2 |  |
| 47 | `election_11_4_2008_2` | float64 | 26,067 | Voted in election_11_4_2008 (1=Yes, 0=No) Data pull 2 |  |
| 48 | `election_5_20_2008_2` | float64 | 23,330 | Voted in election_5_20_2008 (1=Yes, 0=No) Data pull 2 |  |
| 49 | `election_11_6_2007_2` | float64 | 20,485 | Voted in election_11_6_2007 (1=Yes, 0=No) Data pull 2 |  |
| 50 | `election_5_15_2007_2` | float64 | 19,836 | Voted in election_5_15_2007 (1=Yes, 0=No) Data pull 2 |  |
| 51 | `election_11_7_2006_2` | float64 | 19,568 | Voted in election_11_7_2006 (1=Yes, 0=No) Data pull 2 |  |
| 52 | `election_5_16_2006_2` | float64 | 18,532 | Voted in election_5_16_2006 (1=Yes, 0=No) Data pull 2 |  |
| 53 | `score_2` | float32 | 32,634 | Match score - data pull 2 |  |
| 54 | `district_2` | float32 | 32,634 | Congressional district - data pull 2 |  |
| 55 | `data_pull_2` | float32 | 38,242 | In data pull 2 (2013 Voter Data) |  |
| 56 | `score_3` | float32 | 6,006 | Match score - data pull 3 (Cancelled Voter Data) |  |
| 57 | `status_code_3` | str | 6,006 | Status - data pull 3 (Cancelled Voter Data) |  |
| 58 | `party_code_3` | str | 6,006 | Party code - data pull 3 (Cancelled Voter Data) |  |
| 59 | `election_11_5_2013_3` | float64 | 105 | Voted in election_11_5_2013 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 60 | `election_5_21_2013_3` | float64 | 455 | Voted in election_5_21_2013 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 61 | `election_11_6_2012_3` | float64 | 617 | Voted in election_11_6_2012 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 62 | `election_5_15_2012_3` | float64 | 741 | Voted in election_5_15_2012 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 63 | `election_1_31_2012_3` | float64 | 102 | Voted in election_1_31_2012 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 64 | `election_11_8_2011_3` | float64 | 74 | Voted in election_11_8_2011 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 65 | `election_5_17_2011_3` | float64 | 1,040 | Voted in election_5_17_2011 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 66 | `election_11_2_2010_3` | float64 | 1,204 | Voted in election_11_2_2010 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 67 | `election_5_18_2010_3` | float64 | 1,556 | Voted in election_5_18_2010 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 68 | `election_1_26_2010_3` | float64 | 1,803 | Voted in election_1_26_2010 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 69 | `election_11_4_2009_3` | float64 | 3 | Voted in election_11_4_2009 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 70 | `election_5_19_2009_3` | float64 | 2,469 | Voted in election_5_19_2009 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 71 | `election_11_4_2008_3` | float64 | 2,910 | Voted in election_11_4_2008 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 72 | `election_5_20_2008_3` | float64 | 2,799 | Voted in election_5_20_2008 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 73 | `election_11_6_2007_3` | float64 | 2,562 | Voted in election_11_6_2007 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 74 | `election_5_15_2007_3` | float64 | 2,630 | Voted in election_5_15_2007 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 75 | `election_11_7_2006_3` | float64 | 2,808 | Voted in election_11_7_2006 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 76 | `election_5_16_2006_3` | float64 | 2,753 | Voted in election_5_16_2006 (1=Yes, 0=No) data pull 3 (Cancelled Voter Data) |  |
| 77 | `eff_reg_date` | float64 | 6,006 | Effective registration/cancelled date - data pull 3 (Cancelled Voter Data) |  |
| 78 | `data_pull_3` | float32 | 38,242 | In data pull 3 (Cancelled Voter Data) |  |
| 79 | `election_11_4_2008_1_w_cancelled` | float32 | 30,282 |  |  |
| 80 | `election_5_19_2009_1_w_cancelled` | float32 | 14,012 |  |  |
| 81 | `election_11_4_2009_1_w_cancelled` | float32 | 38,212 |  |  |
| 82 | `election_1_26_2010_1_w_cancelled` | float32 | 23,422 |  |  |
| 83 | `election_5_18_2010_1_w_cancelled` | float32 | 18,746 |  |  |
| 84 | `election_5_16_2006_2_w_cancelled` | float32 | 23,472 |  |  |
| 85 | `election_11_7_2006_2_w_cancelled` | float32 | 28,345 |  |  |
| 86 | `election_5_15_2007_2_w_cancelled` | float32 | 21,619 |  |  |
| 87 | `election_11_6_2007_2_w_cancelled` | float32 | 26,402 |  |  |
| 88 | `election_5_20_2008_2_w_cancelled` | float32 | 24,547 |  |  |
| 89 | `election_11_4_2008_2_w_cancelled` | float32 | 31,156 |  |  |
| 90 | `election_5_19_2009_2_w_cancelled` | float32 | 15,735 |  |  |
| 91 | `election_11_4_2009_2_w_cancelled` | float32 | 38,215 |  |  |
| 92 | `election_1_26_2010_2_w_cancelled` | float32 | 24,290 |  |  |
| 93 | `election_5_18_2010_2_w_cancelled` | float32 | 19,776 |  |  |
| 94 | `election_11_2_2010_2_w_cancelled` | float32 | 26,705 |  |  |
| 95 | `include_in_analysis` | int8 | 59,937 | Meets inclusion criteria for analysis |  |
| 96 | `treatment` | int8 | 59,937 | Selected in the lottery |  |
| 97 | `numhh_list` | int8 | 59,937 | Num in HH on list | 1 = signed self up; 2 = signed self up + 1 additional person; 3 = signed self up + 2 additional people |
| 98 | `draw_lottery` | int8 | 59,937 | Lottery draw for treaments and matched draw for controls | 1 = Lottery Draw 1; 2 = Lottery Draw 2; 3 = Lottery Draw 3; 4 = Lottery Draw 4; 5 = Lottery Draw 5; 6 = Lottery Draw 6; 7 = Lottery Draw 7; 8 = Lottery Draw 8 |
| 99 | `in_orig_list` | int8 | 59,937 | In original list |  |
| 100 | `in_list` | int8 | 59,937 | In list data |  |
| 101 | `dt_notify_list` | float64 | 23,867 | Date notified of selection - only defined for treatment variables |  |
| 102 | `dt_notify_lottery` | int16 | 59,937 | Lottery draw date for treatment and matched controls | 17601 = 10mar2008; 17629 = 07apr2008; 17638 = 16apr2008; 17661 = 09may2008; 17694 = 11jun2008; 17727 = 14jul2008; 17756 = 12aug2008; 17786 = 11sep2008 |
| 103 | `age_list` | float64 | 59,937 | Age -- List |  |
| 104 | `birthyear_list` | int16 | 59,937 | Birthyear -- List |  |
| 105 | `female_list` | float64 | 59,937 | Female -- List | 0 = 0: Male; 1 = 1: Female |
| 106 | `english_list` | int8 | 59,937 | English --List | 0 = Did NOT request English materials; 1 = Requested English materials |
| 107 | `have_phone_list` | int8 | 59,937 | Gave phone number -- List | 0 = Did NOT give phone number; 1 = Gave Phone Number |
| 108 | `pobox_list` | int8 | 59,937 | PO Box address -- List | 0 = 0: Not POBOX; 1 = 1: POBOX |
| 109 | `zip_hh_inc_list` | float64 | 57,968 | Zip median HH inc |  |
| 110 | `first_day_list` | int8 | 59,937 | Signed up first day -- List | 0 = Did NOT sign up for lottery list on first day; 1 = Signed up for lottery list on first day |
| 111 | `self_list` | int8 | 59,937 | head of household | 0 = 0: Not Head; 1 = 1: Head |
| 112 | `ohp_all_ever_15jul2010` | int8 | 59,937 | Ever Enrolled in OHP all during ed period (from first notification date(03/10/20 | 0 = NOT enrolled; 1 = Enrolled |
| 113 | `ohp_all_ever_nov2008` | int8 | 59,937 | Ever Enrolled in OHP all during nov2008 period (from first notification date(03/ | 0 = NOT enrolled; 1 = Enrolled |
| 114 | `ohp_all_ever_nov2010` | int8 | 59,937 | Ever Enrolled in OHP all during nov2010 period (from first notification date(03/ | 0 = NOT enrolled; 1 = Enrolled |
| 115 | `ohp_all_ever_01jun2010` | int8 | 59,937 | Ever Enrolled in OHP all during jun_1_2010 period (from first notification date( | 0 = NOT enrolled; 1 = Enrolled |
| 116 | `ohp_all_ever_22jun2010` | int8 | 59,937 | Ever Enrolled in OHP all during jun_2_2010 period (from first notification date( | 0 = NOT enrolled; 1 = Enrolled |
| 117 | `ohp_std_ever_15jul2010` | int8 | 59,937 | Ever Enrolled in OHP std during ed period (from first notification date(03/10/20 | 0 = NOT enrolled; 1 = Enrolled |
| 118 | `ohp_std_ever_nov2008` | int8 | 59,937 | Ever Enrolled in OHP std during nov2008 period (from first notification date(03/ | 0 = NOT enrolled; 1 = Enrolled |
| 119 | `ohp_std_ever_nov2010` | int8 | 59,937 | Ever Enrolled in OHP std during nov2010 period (from first notification date(03/ | 0 = NOT enrolled; 1 = Enrolled |
| 120 | `ohp_std_ever_01jun2010` | int8 | 59,937 | Ever Enrolled in OHP std during jun_1_2010 period (from first notification date( | 0 = NOT enrolled; 1 = Enrolled |
| 121 | `ohp_std_ever_22jun2010` | int8 | 59,937 | Ever Enrolled in OHP std during jun_2_2010 period (from first notification date( | 0 = NOT enrolled; 1 = Enrolled |
| 122 | `ohp_all_end_15jul2010` | int8 | 59,937 | Enrolled in OHP all at end of ed period (07/15/2010) | 0 = NOT enrolled; 1 = Enrolled |
| 123 | `ohp_all_end_nov2008` | int8 | 59,937 | Enrolled in OHP all at end of nov2008 period (11/04/2008) | 0 = NOT enrolled; 1 = Enrolled |
| 124 | `ohp_all_end_nov2010` | int8 | 59,937 | Enrolled in OHP all at end of nov2010 period (11/02/2010) | 0 = NOT enrolled; 1 = Enrolled |
| 125 | `ohp_all_end_01jun2010` | int8 | 59,937 | Enrolled in OHP all at end of jun_1_2010 period (06/01/2010) | 0 = NOT enrolled; 1 = Enrolled |
| 126 | `ohp_all_end_22jun2010` | int8 | 59,937 | Enrolled in OHP all at end of jun_2_2010 period (06/22/2010) | 0 = NOT enrolled; 1 = Enrolled |
| 127 | `ohp_all_mo_15jul2010` | int8 | 59,937 | Number of Months Enrolled in OHP all during ed period (from first notification d | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months; 7 = 7 months; 8 = 8 months; 9 = 9 months; 10 = 10 months; 11 = 11 months; ... (26 codes in all) |
| 128 | `ohp_all_mo_nov2008` | int8 | 59,937 | Number of Months Enrolled in OHP all during nov2008 period (from first notificat | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months; 7 = 7 months; 8 = 8 months; 9 = 9 months; 10 = 10 months; 11 = 11 months; ... (26 codes in all) |
| 129 | `ohp_all_mo_nov2010` | int8 | 59,937 | Number of Months Enrolled in OHP all during nov2010 period (from first notificat | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months; 7 = 7 months; 8 = 8 months; 9 = 9 months; 10 = 10 months; 11 = 11 months; ... (26 codes in all) |
| 130 | `ohp_all_mo_01jun2010` | int8 | 59,937 | Number of Months Enrolled in OHP all during jun_1_2010 period (from first notifi | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months; 7 = 7 months; 8 = 8 months; 9 = 9 months; 10 = 10 months; 11 = 11 months; ... (26 codes in all) |
| 131 | `ohp_all_mo_22jun2010` | int8 | 59,937 | Number of Months Enrolled in OHP all during jun_2_2010 period (from first notifi | 0 = 0 months; 1 = 1 month; 2 = 2 months; 3 = 3 months; 4 = 4 months; 5 = 5 months; 6 = 6 months; 7 = 7 months; 8 = 8 months; 9 = 9 months; 10 = 10 months; 11 = 11 months; ... (26 codes in all) |
| 132 | `dem_08` | float64 | 59,476 |  |  |
| 133 | `weight_15jul2010` | float32 | 59,937 |  |  |
| 134 | `weight_nov2010` | float32 | 59,937 |  |  |
| 135 | `weight_jun2010` | float32 | 59,937 |  |  |
