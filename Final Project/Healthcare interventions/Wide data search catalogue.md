# Wide data search catalogue

Final project, Probability for AI. Search run on 2026-11-19 by the AI (Claude) and four AI subagents, at the student's request, before the model decision.

Policy idea being explored (the student's): would a "healthy habits only" coverage policy, similar to a "careful drivers only" car insurance policy, give equal or better health outcomes while lowering cost or raising access?

This is the one file that describes data sources that exist. Data that is on disk is described in `Data downloads/Download manifest.md`, and the training and test copies in `Comparison of Aggregate Health Metrics/Data pipeline/README.md` (at `Data pipeline/README.md` until 2026-11-21).

## 1. How to read this file

- No data file was downloaded or opened. Everything here comes from web pages, registry or repository records, or search summaries.
- Each row carries an evidence mark:
  - **C** = checked by the main AI against the source in this session (seven items, listed in section 9).
  - **R** = a subagent fetched the page or record. The fetch tool returns a small model's extraction of the page, so R values are one step removed from the source.
  - **S** = from a search-result summary only.
  - **M** = from an AI's memory, not sourced in this session.
- A row's mark is the weakest mark among its main facts unless a cell says otherwise. Anything marked S or M must be re-read at the source before it is cited or used.
- "Open" means a direct download with no account. Access conditions were read as a private individual would meet them; that reading is the AI's, not an official ruling.
- No data here is invented or simulated.

## 2. What the search says about the policy idea

These are summaries of published findings, not results of this project.

- **Habit-based pricing or exclusion, where it was tried, mainly changed coverage, not the habit.** U.S. tobacco premium surcharges: smokers facing medium and high surcharges had insurance coverage 4.3 and 11.6 percentage points lower than smokers facing none, with no gain in quitting (Friedman et al., 2016, abstract; C). West Virginia, Indiana and Iowa Medicaid programmes show the same direction: people ending up in thinner plans or disenrolled (R, S).
- **Rewards raise participation and some measured habits, but measured health and spending barely move.** Illinois Workplace Wellness Study, a large U.S. employer trial, and the 10-state Medicaid incentive programme found little or no change in measured health or spending (R). Payments for quitting smoking are the clearest positive result: pooled risk ratio 1.52 (95% CI 1.33 to 1.74) across 39 trials and 18,303 participants (Cochrane 2025 abstract; C).
- **Deposit contracts (the "punishment" form) work for those who take them, but few do.** Uganda: 24 of 172 made a deposit (C). U.S.: 13.7% accepted a deposit programme against 90.0% for a reward (R). Philippines CARES: 11% took up the contract (S).
- **Selection is the main statistical trap.** Observational programmes show healthier, cheaper participants, but the Illinois trial showed that people who join were already healthier and cheaper beforehand (R). A "healthy habits only" policy can look good for the same reason.

## 3. Shortlist: fits the question and is open now

| Source | Why it fits | What exists | Access | Mark |
|---|---|---|---|---|
| Chamie et al. 2021, Uganda | One trial with a reward arm, a deposit-contract arm and a control arm | Person-level file `aim3trial_final.tab` (408 KB) and data dictionary. Retested at 3 and 6 months: control 33/180, reward 89/172, deposit 28/172 | Open, CC0. https://doi.org/10.7910/DVN/PXCL0W | C |
| Wisconsin Medicaid quitline trial (NCT02713594) | Reward, verified by urine cotinine or breath CO | Counts per arm: incentive 205/948, control 131/952 | Open registry record. https://clinicaltrials.gov/study/NCT02713594 | C |
| Illinois Workplace Wellness Study | Randomised reward programme with clinician-measured biometrics and claims (cost) | Person-level CSV and Stata files, codebooks, 4,834 subjects | Open, CC0 plus terms of use. https://github.com/reifjulian/illinois-wellness-data | C |
| Cochrane review of quit incentives (2025) | 48 trials in many countries, including one in the Philippines and two in Thailand | Pooled results confirmed. Counts per trial not confirmed | Full text refused automated access; needs the browser | C for the abstract |
| CARES commitment contract, Philippines | The only Philippine incentive trial found; deposit lost on a failed urine test | Replication data at the AEA and Harvard Dataverse doi:10.7910/DVN/28273 | Posted; files not opened | S |
| Anderson et al. 2021, U.S. Medicaid ("In It To Quit") | Reward plus optional deposit contract, biochemically confirmed | One zip, 214 KB | Open, CC0. https://doi.org/10.7910/DVN/T2HN28 | R |
| Oregon Health Insurance Experiment | Randomised coverage; shows what coverage does for people a strict policy would exclude | Public use data zip. Variable list not confirmed | Free with terms (no commercial use). https://www.nber.org/research/data/oregon-health-insurance-experiment-data | R for access, M for contents |
| NHANES + public-use linked mortality | Measured habit markers per person, then death | Lab files and mortality files, joined on `SEQN`; deaths to 31 Dec 2019 | Open. https://wwwn.cdc.gov/nchs/nhanes/ and the FTP folder in section 6 | R, folder C |
| WHO GHO API, World Bank API | Country-year cost and access indicators, both carry PHL and USA | See section 7 | Open, no key | C for one GHO query |

## 4. Randomised trials of rewards, deposits or penalties with a measured outcome

### Smoking

| # | Trial | Country | Intervention | Outcome measurement | People | Result per arm | Data | Mark |
|---|---|---|---|---|---|---|---|---|
| 1 | Volpp et al., NEJM 2009 | U.S. | Reward up to $750 | Biochemically confirmed | 878 (436 vs 442) | Quit at 9 or 12 months 14.7% vs 5.0% | None found | R |
| 2 | Halpern et al., NEJM 2015 | U.S. | Reward (~$800) or $150 deposit + $650, individual or group, vs usual care | Not in abstract | 2,538 (registry lists 2,185; unresolved) | 6-month abstinence: reward 15.7%, deposit 10.2%, usual care 6.0%; acceptance 90.0% vs 13.7% | No posted results; full text in PMC not read | R |
| 3 | Halpern et al., NEJM 2018 | U.S. | $600 reward, $600 redeemable deposit, free aids, e-cigarettes, usual care | Not in abstract | 6,006 | Sustained abstinence: usual care 0.1%, aids 0.5%, e-cigarettes 1.0%, reward 2.0%, deposit 2.9% | None found | R |
| 4 | Wisconsin Medicaid quitline (NCT02713594) | U.S. | Reward for quitline participation | Urine cotinine or breath CO | 1,900 | 205/948 vs 131/952 | Registry counts, open | C |
| 5 | Anderson et al. 2021, "In It To Quit" | U.S. | Reward, then optional deposit contract | Biochemically confirmed | 311 | Odds ratios only in abstract | Person-level, open, CC0: doi:10.7910/DVN/T2HN28 | R |
| 6 | Tappin et al., BMJ 2015 (CPIT II) | UK | Vouchers up to £400, pregnancy | Saliva or urine cotinine | 612 | 69/306 vs 26/303 (a secondary paper gives 68 vs 25) | None flagged | R |
| 7 | Tappin et al., BMJ 2022 (CPIT III) | UK | Vouchers up to £400, pregnancy | Self-report plus saliva cotinine | 944 | 126/471 vs 58/470 | Not read (403) | R |
| 8 | Berlin et al., BMJ 2021 | France | Vouchers, pregnancy | Not in abstract | 460 | 38/231 vs 17/229 | Not checked | R |
| 9 | Etter & Schmid, JACC 2016 | Switzerland | Reward up to US$1,650 | Breath CO and saliva cotinine | 805 (401 vs 404) | 9.5% vs 3.7% | Not found | R |
| 10 | CARES, Giné, Karlan, Zinman 2010 | Philippines | Deposit lost on failed test | Urine nicotine and cotinine strip | Not read | 3.4 to 5.7 points more likely to pass at 12 months; 11% take-up | AEA zip; Dataverse doi:10.7910/DVN/28273 | S |
| 11 | White et al. 2013 | Thailand | Deposit contract, team incentive, text reminders | Biochemically verified | 200 | 58/131 vs 13/69 | Registry NCT01311115 has posted results | S |
| 12 | SMILE | Thailand | Deposit contracts, individual or team bonuses, worksites | Biochemically verified | 4,241 | Best arm +9 percentage points | Not found | S |

### Alcohol

| # | Trial | Country | Intervention | Outcome measurement | People | Result | Data | Mark |
|---|---|---|---|---|---|---|---|---|
| 13 | Schilbach, AER 2019 | India | Reward for sobriety; option to set own sobriety incentive | Breathalyser (M) | 229 | Daytime drinking fell; overall drinking unchanged | openICPSR doi:10.3886/E116192V1 (page 403) | R, access M |
| 14 | McDonell et al. (HONOR), JAMA Psychiatry 2021 | U.S. | Prize draws for alcohol-negative urine | Urine ethyl glucuronide | 158 (75 vs 83) | Negative at 16 weeks 59.4% vs 38.3% | No posted results | R |
| 15 | Petry et al. 2000 | U.S. | Prize draws | Breathalyser | 42 | Retained 84% vs 22% | None found | R |

### Weight and physical activity

| # | Trial | Country | Intervention | Outcome measurement | People | Result | Data | Mark |
|---|---|---|---|---|---|---|---|---|
| 16 | Volpp et al., JAMA 2008 | U.S. | Lottery reward arm and deposit arm vs control | Weigh-ins | 57 | Met target: deposit 47.4%, lottery 52.6%, control 10.5% | None found | R |
| 17 | John et al. 2011 | U.S. | Deposit matched 1:1 | Weigh-ins | Not in abstract | 8.70 lb vs 1.17 lb lost | None found | R |
| 18 | Patel et al., Ann Intern Med 2016 (NCT02030119) | U.S. | Gain reward, lottery, loss-framed (money taken away) | Daily steps | 281 | Share of days at goal: control 0.30, gain 0.35, lottery 0.36, loss 0.45 | Registry results, open | R |
| 19 | Finkelstein et al. (TRIPPA) 2016 | Singapore | Cash or charity reward with tracker | Sealed accelerometer | 800 | Cash +29 min/week at 6 months | Not found | R |
| 20 | Royer, Stehr, Sydnor, AEJ Applied 2015 | U.S. | Gym reward, then self-funded commitment contract | Gym records | Not read | Commitment option gave long-run change | openICPSR doi:10.3886/E116330V1 (page 403) | R, access M |
| 21 | Aggarwal, Dizon-Ross, Zucker, NBER w27079 | India | Mobile credit for step targets | Pedometers | 3,192 | +1,266 steps per day | Data appendix link, not opened | R, S |

### Workplace wellness, medication, check-ups, screening

| # | Trial | Country | Intervention | Outcome measurement | People | Result | Data | Mark |
|---|---|---|---|---|---|---|---|---|
| 22 | Illinois Workplace Wellness Study | U.S. | Cash and paid time off for screenings and activities | Clinician biometrics, claims | 4,834 (3,300 vs 1,534) | No significant effect on measured health or spending | Open, CC0, GitHub | C for the repository, R for results |
| 23 | Song & Baicker, JAMA 2019 | U.S. | Worksite wellness programme | Clinical screening, claims | 32,974; 160 worksites | Self-reported exercise up; no clinical or spending change | None found | R |
| 24 | Volpp et al. (HeartStrong) 2017 (NCT01800201) | U.S. | Adherence-conditional lottery | Electronic pill bottles, pharmacy claims | 1,509 | Adherence 0.46 vs 0.42 | Registry results, open | R |
| 25 | Thirumurthy et al., Lancet HIV 2019 | Uganda | Reward for viral suppression | Viral load test | 400 | 168/203 vs 156/197 | Not found | R |
| 26 | Bai, Handel, Miguel, Rao 2021 | India | Commitment contracts for doctor visits | Visits, health outcomes | Not read | No effect | Re-analysis files doi:10.7910/DVN/761OT1; original data not confirmed | S, R |
| 27 | Chamie et al., PLoS Med 2021 | Uganda | $7 reward arm, $6 deposit arm, control | Clinic-recorded HIV retesting | 524 | 89/172, 28/172, 33/180; 24/172 made a deposit | Person-level, open, CC0 | C |
| 28 | Thornton, AER 2008 | Malawi | Reward for collecting HIV results | Collection at centre | Not read | 34% without incentive; smallest incentive about doubled it | openICPSR doi:10.3886/E113268V1 | R, S |

### Vaccination

| # | Trial | Country | Intervention | Outcome measurement | People | Result | Data | Mark |
|---|---|---|---|---|---|---|---|---|
| 29 | Banerjee et al., BMJ 2010 | India | 1 kg lentils per immunisation | Not confirmed | 134 villages | Fully immunised 38.3%, 16.6%, 6.2% | Open, CC0: doi:10.7910/DVN/YBO5EV | S, R |
| 30 | Campos-Mercade et al., Science 2021 | Sweden | SEK 200 | Administrative vaccination records | 8,286 | 75.6% vs 71.6% | Zenodo doi:10.5281/zenodo.5529625 (files not confirmed) | R |
| 31 | Duch et al., Ghana | Ghana | $3 or $10 | Verified vaccination | 7,227 | 36.6% vs 30.3% | Open, CC0: doi:10.7910/DVN/X5MBHP | R |
| 32 | Jacobson et al., Vaccine 2022 | U.S. | $10 or $50 | Not in abstract | 2,701 | Not in abstract | Not checked | R |

### Reviews and further leads

- **Cochrane, Notley et al. 2025** (C, abstract via the University of East Anglia repository): 48 mixed-population studies, more than 21,924 participants, 15 new. Pooled at six months or more: risk ratio 1.52 (95% CI 1.33 to 1.74), 39 studies, 18,303 participants, high certainty. Pregnancy: risk ratio 2.13 (1.58 to 2.86), 13 studies, 3,942 participants. Countries: 33 U.S., two Thailand, one each Philippines, Hong Kong, South Africa, the rest European. Counts per trial: not confirmed.
- **Giles et al., PLoS One 2014** (R): 16 U.S. studies; per-arm counts are in a supplementary table, not read.
- **ClinicalTrials.gov trials with posted per-arm results, not investigated** (R, listing only): NCT02210832, NCT02737566, NCT01900392, NCT02538783, NCT02957539, NCT02688621, NCT03911141, NCT03089320, NCT05319977, NCT04930198.
- **No further Philippine incentive trial with a verified habit outcome was found** beyond CARES (one search).

## 5. Real policies that tie money, premiums, benefits or coverage to behaviour

| # | Programme | Country | What is rewarded or punished | Best evaluation | Finding | Public data | Mark |
|---|---|---|---|---|---|---|---|
| 1 | Pantawid Pamilyang Pilipino Program (4Ps) | Philippines | Cash conditional on child health and schooling behaviours | Cluster-randomised, 130 villages | Severe stunting at 6–36 months fell 10.2 points; no change in stunting or underweight | Trial microdata **not public** per the AEA registry | R |
| 2 | Sin Tax Reform Act 2012 | Philippines | Higher excise on tobacco and alcohol; revenue funds PhilHealth premiums of the poor | Before/after, no randomisation | Tobacco use 28.3% (2009) to 23.8% (2015), self-reported | World Bank book (page 403); survey microdata location not confirmed | R, S |
| 3 | PhilHealth contributions | Philippines | No pricing by habit found: premium is a share of income | None | Serves as the "no habit rating" baseline | Annual statistics PDFs, open | S, R |
| 4 | ACA tobacco premium surcharge | U.S. | Insurers may charge tobacco users up to 50% more | Natural experiment | Coverage 4.3 and 11.6 points lower under medium and high surcharges; no gain in quitting | BRFSS is open | C for the abstract |
| 5 | Employer wellness rule (2013) | U.S. | Rewards up to 30% of coverage cost, 50% for tobacco programmes | None (a rule) | — | Federal Register, open | R |
| 6 | Illinois Workplace Wellness Study | U.S. | See trial 22 | Randomised | See trial 22 | Open | C, R |
| 7 | Large-employer worksite wellness trial | U.S. | See trial 23 | Cluster-randomised | See trial 23 | Not checked | R |
| 8 | Medicaid Incentives for Prevention of Chronic Diseases | U.S., 10 states | Gift cards and points for quitline calls, classes, weight loss, tobacco-free breath tests | Randomised within states | More use of preventive services; small health gains; few spending changes (5 of 36 arms significant) | Report open; no microdata | R |
| 9 | West Virginia Mountain Health Choices | U.S. | Enhanced plan for signing a healthy-conduct agreement; basic plan otherwise | Natural experiment | Emergency visits rose overall; programme abandoned in 2010 | None seen | R, S |
| 10 | Healthy Indiana Plan 2.0 | U.S. | Paying contributions earns a fuller plan; non-payers drop to basic or are locked out 6 months | Descriptive, no control group | Fuller-plan members used more preventive care but were sicker (selection); 2,677 disenrolled for non-payment | Report open; no microdata | R, S |
| 11 | Healthy Michigan Plan | U.S. | Lower cost-sharing for a health risk assessment and a healthy-behaviour commitment | Survey | 2.5% of completers named the reward as the reason | Paper open; no microdata | R |
| 12 | Iowa Healthy Behaviors | U.S. | Wellness exam and assessment waive a monthly premium | Descriptive | 9 in 10 did not know premiums could be waived | Secondary source | R |
| 13 | Florida Medicaid Enhanced Benefits Rewards | U.S. | Credits for healthy behaviours | Descriptive | About 10% of earned credits claimed | Not checked | S |
| 14 | Oregon Health Insurance Experiment | U.S. | Not habit-conditional: randomised coverage | Randomised lottery | Not re-read | Open with terms; variable list not confirmed | R, M |
| 15 | RAND Health Insurance Experiment | U.S. | Not habit-conditional: randomised cost-sharing | Randomised | Cost sharing cut use with negligible average health effect | ICPSR 6439 (page 403) | R, S |
| 16 | Progresa / Oportunidades | Mexico | Cash conditional on clinic visits and schooling | Community-randomised phase-in | Early child height gains; no difference at 10 years | Status unclear | R, S |
| 17 | RESPECT trial | Tanzania | Cash for testing negative for curable infections | Randomised, 2,399 | High-value arm adjusted risk ratio 0.73 | Paper open | R |
| 18 | Health insurance bonus programmes | Germany | Bonus for screening, vaccination, prevention courses | Matched cohort, voluntary | 97 euros net lower cost per member; volunteer bias flagged | None | R |
| 19 | Discovery Vitality | South Africa | Points and discounts for gym visits, screening, healthy food | Observational | Engaged members had lower costs; not randomised | None (insurer-held) | R |
| 20 | Specific health check-ups ("metabo" law) | Japan | Lifestyle guidance assigned above a waist cut-off | Regression discontinuity, 74,693 men | −0.29 kg in year 1, gone by years 3–4; no effect on blood pressure, HbA1c, LDL | Paper open | R |
| 21 | National Steps Challenge | Singapore | Vouchers for step targets | Regression discontinuity | +1,437 steps per day | On request only | R |
| 22 | Surgery restrictions by BMI or smoking | England | Routine surgery refused or delayed | None on outcomes | 34% of local commissioners had such a policy (2016) | Press release, report | R, S |

Not covered by the search: DOH data sets, UK Vitality, any country charging more by BMI in public insurance (none was found), and the current status of the Michigan and Iowa rules.

## 6. Person-level datasets: a measured habit or exposure, then a later outcome

### NHANES details (R, from the NCHS codebook and the 2017–2018 file pages; the FTP folder listing is C)

- Join key: `SEQN`.
- Serum cotinine 2017–2018: file `COT_J.xpt`, variable `LBXCOT` (ng/mL).
- Liver enzymes 2017–2018: file `BIOPRO_J.xpt`, variables `LBXSATSI` (ALT), `LBXSASSI` (AST), `LBXSGTSI` (GGT).
- File names for earlier cycles are from memory and must be checked on each cycle's page.
- Mortality file variables: `ELIGSTAT`, `MORTSTAT`, `UCOD_LEADING` (10 groups), `DIABETES`, `HYPERTEN`, `PERMTH_INT`, `PERMTH_EXM`.
- For the 2015–2018 cycles only three cause groups are released: heart disease, cancer, all other.
- Deaths are followed to 31 December 2019. Vital status is unaltered; follow-up time or cause may be synthetic for some records.
- Folder: https://ftp.cdc.gov/pub/Health_Statistics/NCHS/datalinkage/linked_mortality/

### Table

| # | Dataset | Country | Measured exposures | Later outcome | Access for a private individual | Mark |
|---|---|---|---|---|---|---|
| 1 | NHANES 1999–2018 + linked mortality | U.S. | Cotinine, liver enzymes, glucose, lipids | Death, cause in 10 groups | Open | R |
| 2 | NHANES III + linked mortality | U.S. | Cotinine, liver enzymes, HbA1c (M) | Death | Open | R, M |
| 3 | NHANES 2003–2006 accelerometer | U.S. | Hip-worn accelerometer | Death via row 1 | Open | S |
| 4 | NHEFS (NHANES I follow-up) | U.S. | Baseline exam and labs | 1992 mortality file, hospital stays | Open | R |
| 5 | NHIS + linked mortality | U.S. | None (self-report) | Death | Open | R |
| 6 | Framingham teaching dataset | U.S. | Blood pressure, cholesterol, BMI, glucose; smoking self-reported | Death, heart attack, stroke with times | Request form needs an institutional email; doubtful | R |
| 7 | NLST | U.S. | CT and X-ray screening | Lung cancer, death | Project approval | R |
| 8 | HRS | U.S. | Blood spots: HbA1c, cholesterol | Death date | Registration; biomarkers need an extra form | S |
| 9 | MHAS | Mexico | Biomarkers in sub-samples | Deaths via follow-up | Registration. **Terms forbid processing with AI tools** | R |
| 10 | CRELES | Costa Rica | Fasting blood and urine | Deaths tracked | ICPSR public-use | S |
| 11 | Cebu Longitudinal Health and Nutrition Survey | Philippines | Anthropometry; blood pressure, glucose, lipids in 2005 | Later waves; no registry link | Dataverse; file list not verified (blocked) | R, S |
| 12 | FNRI National Nutrition Survey / ENNS public use files | Philippines | Anthropometry, biochemical, clinical | None (no follow-up) | Site returned HTTP 500; not verified | S |
| 13 | Longitudinal Study of Ageing and Health in the Philippines | Philippines | Anthropometry | 1,579 of 5,985 dead by wave 2 | No access statement found | R |
| 14 | IFLS | Indonesia | Blood pressure, blood spots (CRP, HbA1c) | Deaths between waves | Free registration | R, S |
| 15 | CHNS | China | 26 fasting blood measures (2009) | Later waves | Registration and agreement | R, S |
| 16 | CHARLS | China | Venous blood 2011, 2015 (M) | Exit modules | Sign-up; approval | R, M |
| 17 | LASI | India | Blood spots, spirometry | None public yet | Academic request with ID; doubtful | R |
| 18 | KLoSA | South Korea | No blood (M) | Exit files | Sign-up | S |
| 19 | WHO SAGE | China, Ghana, India, Mexico, Russia, South Africa | Blood pressure, blood spots (M) | Follow-up waves | Login; unclear | R, M |
| 20 | HAALSI | South Africa | Blood pressure, glucose, lipids, blood spots | Death between waves | ICPSR public-use | S |
| 21 | SHARE | Europe, Israel | Grip, blood spots wave 6 (M) | End-of-life interviews | Without affiliation "only in justified cases" | R, M |
| 22 | ELSA | England | Nurse-visit blood (M) | Follow-up waves | UK Data Service End User Licence | R, M |
| 23 | UK Biobank | UK | Blood biochemistry, accelerometer | Death, cancer, hospital links | Fee and institutional application; no | S, M |
| 24 | Gateway to Global Aging | 44 countries | Depends on study | Harmonised end-of-life files | Account plus each study's approval | R, S |
| 25 | Chen et al. 2018 health-check cohort (Dryad) | China | BMI, fasting glucose | Incident diabetes (4,174 of 211,833) | Open, one 28 MB file | R |
| 26 | Heart failure clinical records (UCI) | Pakistan (M) | Serum creatinine, sodium, ejection fraction | Death, with days | Open, CC BY 4.0 | R |
| 27 | `nafld` in the R `survival` package | U.S. | Measured weight, BMI, lab rows | Death | Ships with R | R |
| 28 | MIMIC-IV demo | U.S. | Hospital lab values | In-hospital death | Demo open | S |

Restricted sources found in the first search and still restricted: Korea KNHANES linked mortality, Health Survey for England (cotinine), Australia National Health Measures Survey, PLCO, BioLINCC Lung Health Study.

## 7. Official statistics: cost, access, outcomes

### Cross-country

| # | Source | Coverage | What it holds | Kind of figure | Access | Mark |
|---|---|---|---|---|---|---|
| 1 | WHO Global Health Observatory API | Countries, by year | Out-of-pocket share `GHED_OOPSCHE_SHA2011`; alcohol-attributable deaths `SA_0000001844`; tobacco prevalence `M_Est_tob_curr` | Mixed; attributable deaths are modelled | Open, no key. Base `https://ghoapi.azureedge.net/api` | C for one query (PHL out-of-pocket share 2020–2023: 44.56, 41.22, 44.63, 44.36), R for the rest |
| 2 | WHO Global Health Expenditure Database | 195 countries, 2000 on | Health spending by source and function | National health accounts | Open | R |
| 3 | WHO Mortality Database | Member states, 1950 on | Registered deaths by cause | Observed counts | Open zip of CSV; non-commercial; no redistribution | R |
| 4 | World Bank World Development Indicators | 200+ countries | `SH.XPD.CHEX.PC.CD` health spending per person (PHL 2022 = 182.93, USA 2022 = 12,586.20 US$) | Compiled | Open API, no key, CC BY 4.0 | R |
| 5 | World Bank Health Nutrition and Population Statistics | National | Wider health set | Compiled | Open, CC BY 4.0 | R |
| 6 | OECD Health Statistics | OECD members (U.S. yes, Philippines no) | Waiting times, coverage, beds, physicians, avoidable mortality, tobacco and alcohol consumption | Country submissions | Open SDMX API, no key | R, M |
| 7 | Eurostat health database | Europe | Unmet need for medical care `hlth_silc_08`, causes of death | Survey and registered counts | Open API | R, M |
| 8 | IHME Global Burden of Disease results | 200+ countries | Deaths attributable to tobacco, alcohol | **Modelled** | Account; non-commercial terms (page 403) | S, M |
| 9 | UN SDG Global Database | Member states | Indicator 3.8.2 and others | Agency estimates | Open API (metadata call worked) | R, M |
| 10 | UNdata / World Population Prospects | Country-year | Population, deaths | Modelled | Not confirmed | M |
| 11 | Our World in Data | Global | Deaths by risk factor | Re-publication of IHME and WHO | Open; original licence applies | R |

Total tobacco-attributable deaths by country were not found in the WHO API; the only source located is IHME (modelled), plus a U.S. source with 2005–2009 data.

### United States

| # | Source | Coverage | What it holds | Kind of figure | Access | Mark |
|---|---|---|---|---|---|---|
| 12 | MEPS Household Component | Person level, yearly; 2023 file has 18,919 persons | Spending, out-of-pocket, insurance, access to care | Survey | Open download | R |
| 13 | National Health Expenditure Accounts | National 1960–2024, states | Spending by service and payer | Accounting estimates | Open zip | R |
| 14 | CDC WONDER Underlying Cause of Death | County to national | Death counts and rates by cause | Observed | Open after agreeing to terms; API national only | R |
| 15 | CDC SAMMEC | States, 2005–2009 only | Smoking-attributable deaths | Modelled; old | Open | R |
| 16 | CDC ARDI | States, 2020–2021 | Alcohol-attributable deaths | Modelled | Open reports | R |
| 17 | CMS Medicare Geographic Variation | County, 2014–2024 | Spending and use per beneficiary | Claims aggregates | Site 403; open per search | S |
| 18 | BRFSS | Person level with state; 2024 has 457,670 records | Insurance, cost barriers, smoking, alcohol | Survey, self-report | Open | R, M |
| 19 | CDC PLACES | County to census tract | Uninsured, check-ups, outcomes | **Modelled** from BRFSS | Open | R |
| 20 | County Health Rankings | Counties, 2010–2025 | Uninsured, physician ratio, premature death | Compilation; not a government source | Open | R, M |
| 21 | HCUP | Discharge level | Hospital stays, costs | Administrative | Microdata is purchased | R |
| 22 | KFF State Health Facts | States | Coverage, costs | Re-publication | Open | R |

### Philippines

Most Philippine government sites returned HTTP 403 to automated access, so most rows rest on search summaries.

| # | Source | Coverage | What it holds | Kind of figure | Access | Mark |
|---|---|---|---|---|---|---|
| 23 | PSA OpenSTAT | National, some regional | Registered deaths (folder `DB__1A__VS__DE`); health accounts (folder `DB__2B__SA__HA`) | Counts; accounting estimates | 403 to automation; API format not confirmed | S |
| 24 | PSA "Causes of Death in the Philippines" | National, regional | Registered deaths by cause; provisional figures rise as late registrations arrive | Observed counts | 403 to automation; PDF and Excel | S |
| 25 | Philippine National Health Accounts | National, yearly | Health spending per person; household out-of-pocket share 41.2% (2025) | Accounting estimates | 403 to automation | S |
| 26 | PhilHealth Stats and Charts | National, 2007–2026 | Beneficiaries, accredited facilities, claims paid | Administrative | Open, PDF only | R for the list, S for figures |
| 27 | DOH Field Health Services Information System | National, regional | Service counts, leading causes | Facility reports | 403 to automation; PDF | S |
| 28 | DOH National Health Facility Registry | Facility level | Facilities and beds | Registry | 403 to automation | S |
| 29 | Family Income and Expenditure Survey | Household | Health spending | Survey | PSADA registration; 403 to automation | S |
| 30 | National Demographic and Health Survey | Household, woman | Insurance coverage, care-seeking | Survey | PSADA public use files for some years; 2017 and 2022 via the DHS Program with registration | S |

## 8. Sources that can be joined

- **Lab files + mortality file (NHANES):** same person, key `SEQN` (R).
- **Trials pooled across countries:** same outcome type (verified quitting) with counts per arm: Wisconsin, CPIT II, CPIT III, Berlin, Thailand, plus person-level CARES, Chamie and Anderson.
- **WHO API + World Bank API:** country code and year; both carry PHL and USA (R). Their health-spending series share one origin, so they are not independent measurements (M).
- **WHO Mortality Database + WHO or World Bank indicators:** country-year, through the WHO country code file (R).
- **U.S. county sources:** CDC WONDER, County Health Rankings, PLACES, Medicare Geographic Variation, by county code and year (M for the key).
- **U.S. state sources:** ARDI, SAMMEC, state health accounts, BRFSS, by state; reference periods differ (R).
- **MEPS files with each other:** person key `DUPERSID` (R).
- **Philippines:** causes of death + health accounts + PhilHealth, by year, and by region where regional tables exist (M). PhilHealth is PDF only.
- **Area-level joins cannot support a causal claim about individuals.**

## 9. What the main AI checked itself

| Claim | Source checked | Result |
|---|---|---|
| Wisconsin quitline counts 205/948 vs 131/952, urine cotinine or breath CO | ClinicalTrials.gov record NCT02713594 | Agrees |
| Chamie dataset: two files, CC0, unrestricted | Harvard Dataverse record | Agrees |
| Chamie counts 33/180, 89/172, 28/172; 24/172 deposited | Europe PMC abstract, PMID 33945526 | Agrees |
| Illinois data repository: CSV and Stata, CC0, 4,834 subjects, terms of use | GitHub repository page | Agrees; arm sizes not on that page |
| WHO API returns Philippine out-of-pocket share without a key | Live query | Agrees |
| ACA surcharge: coverage −4.3 and −11.6 points, no gain in quitting | Europe PMC abstract, PMID 27385231 | Agrees |
| Cochrane 2025 figures | University of East Anglia repository record | Resolves the conflict below |
| NHANES mortality files exist in the public FTP folder | FTP folder listing (earlier search) | Agrees |

Everything else in this file is as reported by a subagent and has not been re-checked.

## 10. Conflicts and unresolved points

- **Cochrane 2025, resolved:** 48 studies were included; 39 of them, with 18,303 participants, were pooled for the main result. Earlier notes that gave only one of the two figures were each partly right.
- **Halpern 2015:** abstract says 2,538 enrolled, registry says 2,185. Not resolved.
- **CPIT II:** 69 vs 26 quitters in the main paper, 68 vs 25 in a secondary paper. Not resolved.
- **PSADA NDHS public use years:** one search says 2003 and 2013, another says 1998, 2003 and 2013. Not resolved; the page blocks automation.
- **PhilHealth 2025 member and dependent split:** two versions disagree. Not resolved.
- **Cebu survey:** "available publicly without restriction" on the project page, but a search summary shows an access-denied file. Not resolved.
- **Oregon public use file contents:** not confirmed by any page read.
- **CARES:** figures are from search summaries only.

## 11. Terms that limit use

- **MHAS (Mexico):** terms forbid processing the data with AI tools. The AI will not handle it.
- **Oregon experiment:** no commercial use, no identifying subjects, cite the data.
- **WHO Mortality Database:** non-commercial, no redistribution of copies.
- **IHME:** non-commercial user agreement.
- **Illinois wellness data:** do not investigate individual subjects; cite the QJE article.
- **CDC WONDER:** do not publish counts of 9 or fewer.
- Terms are accepted by the student, not by the AI.

## 12. Where the student's browser and downloads are needed

Pages that refused automated access and matter for the shortlist:

| Page | What to confirm there |
|---|---|
| Cochrane review full text, https://www.cochranelibrary.com/cdsr/doi/10.1002/14651858.CD004307.pub7/full | Whether quitters and totals are listed per trial and arm (the "Analyses" section) |
| PSA OpenSTAT, https://openstat.psa.gov.ph/ | The API request format; the deaths and health-accounts tables |
| PSA Data Archive, https://psada.psa.gov.ph/catalog/NDHS | Which survey years are public use files |
| FNRI eNutrition, https://enutrition.fnri.dost.gov.ph/ | Public use file components, years and terms |
| Cebu survey Dataverse, https://dataverse.unc.edu/dataverse/cebu | Which files are open |
| openICPSR packages (E116192, E116330, E113268) | Access conditions |
| NBER Oregon data page | The codebook and variable list |

All downloads that this section first listed were made on 2026-11-19, by the AI or by the student; the manifest lists them with their sources.

## 13. Updates after files were opened (2026-11-19)

What the downloaded files contain is described in one place only: `Data downloads/Download manifest.md`. Where that file and the marks in sections 3 to 6 differ, the manifest is right, because it rests on the opened files.

### Singapore Ministry of Health pages (suggested by the student)

Read by the main AI through the fetch tool (mark R).

- **Resources and statistics**, https://www.moh.gov.sg/others/resources-and-statistics/ : 137 items from 1997 to 2026. The first page shows waiting times for admission, emergency attendances, bed occupancy, polyclinic waiting times, principal causes of death, hospital admission rates by age and sex, and the National Population Health Survey 2025 report. No item on the first page covers costs, bills, insurance or subsidies. Formats, download options and terms are not stated on the listing. The other pages of the listing were not read.
- **Schemes and subsidies**, https://www.moh.gov.sg/managing-expenses/schemes-and-subsidies/ : names 28 schemes (among them MediShield Life, MediSave, MediFund, Integrated Shield Plans, CareShield Life, Healthier SG screening and vaccination subsidies). The page has no premiums, deductibles, co-insurance figures or data files, and does not tie any payment to smoking or lifestyle. Enrolment in Healthier SG gives "special subsidies" for vaccinations.
- **What they add:** access measures (waiting times, bed occupancy) and outcome counts (causes of death) for one more country, and a description of a system built on compulsory savings and co-payment. They are country-level figures and policy rules, not person-level data, so they describe a system; they cannot show what a co-payment does to a person.

## 14. Notes on how the search was run

- Four subagents searched in parallel: trials; real policies; person-level datasets; official statistics. Each marked its facts as read, search or memory.
- The fetch tool saved several report and documentation PDFs (not data) in the AI session's own tool-results folder, outside this repository, when it could not parse them in place. No project file was created by the subagents.
- Sources came first from government sites, WHO, the World Bank, the OECD, NBER, PubMed and Europe PMC, Cochrane, and data repositories (Harvard Dataverse, openICPSR, Zenodo, Dryad, GitHub).

## 15. Second search: out-of-pocket payment and insurance cost (2026-11-19)

Run at the student's request ("search more first") by two more AI subagents. The marks C, R, S and M mean the same as in section 1. Nothing was downloaded in this search.

### 15.1 What this search says about the policy idea

Summaries of published findings, not results of this project.

- **Making people pay cuts use of care, including care that matters.** RAND Health Insurance Experiment: people who paid a share made about one-third fewer physician visits and had about one-third fewer hospitalisations. Free care lowered diastolic blood pressure by 3 mm Hg in low-income people with high blood pressure and improved poor vision; there was no significant effect on eight other health measures for the average participant (Brook et al., 1983, abstract; C).
- **Removing payment for one disease's drugs gives small, uncertain health gains.** After heart attack (MI FREEE, U.S.): first vascular event 11.0 against 12.8 per 100 person-years (R). Alberta trial of waived copayments on heart drugs: 521 against 533 events, not significant (R). Free essential medicines in Ontario: adherence 151/395 against 104/391 (R).
- **Natural experiments point the same way.** Smaller drug budgets in U.S. Medicare were followed by higher mortality (R). Copay increases for retirees cut visits and drugs but raised hospital use (R). Quebec's drug coinsurance was followed by more serious adverse events (R).
- **Singapore charges by disease; the Philippines does not.** Singapore's MediShield Life adds 30% to the premium for the first 10 years for listed serious pre-existing conditions, and nobody is refused coverage (MOH page; C). PhilHealth sets benefit package amounts by disease, but its premium depends on income only (R, S).
- **No policy was found, in either search, that charges or excludes by habit in public insurance apart from tobacco surcharges.**

### 15.2 Cost-sharing trials and natural experiments

| # | Study | Country | Payment rule changed | Design | Measured outcomes | People | Data for a private individual | Mark |
|---|---|---|---|---|---|---|---|---|
| 1 | RAND Health Insurance Experiment (ICPSR 6439) | U.S., 1974–1982 | Free care against 25%, 50% or 95% coinsurance with caps | Randomised | Claims, health status, physiologic measures, habits | 8,254 assigned to a plan | Public-use files at ICPSR; page 403; a free account is believed enough (M). Location of blood pressure not confirmed | R, C for the 1983 results |
| 1a | RAND cleaned analysis file (Aron-Dine, Einav, Finkelstein 2013) | U.S. | Same | Re-analysis | Spending, use by plan | 5,800+ people | openICPSR 113919; page 403; free account (M) | R |
| 1b | `RandHIE` teaching extract (Cameron and Trivedi 2005; R package `sampleSelection`) | U.S. | Variables `plan`, `coins`, `idp`, `mdeoff` | Randomised | Spending by type, visits, admissions, general and mental health indexes, chronic disease count, self-rated health. No blood pressure | Row count not on the page | Open, no account: https://vincentarelbundock.github.io/Rdatasets/doc/sampleSelection/RandHIE.html | C for the variable list |
| 2 | MI FREEE (Choudhry et al., NEJM 2011) | U.S. | Copayments removed for heart drugs after heart attack | Cluster-randomised | Vascular events, adherence, spending (claims) | 2,845 vs 3,010 | Not available | R |
| 3 | ACCESS (Campbell et al., Circulation 2023) | Canada | 30% copayment waived on heart drugs, low-income seniors | Randomised | Death, heart attack, stroke (administrative) | 4,761 | Not available; counts in the abstract | R |
| 4 | CLEAN Meds (Persaud et al., JAMA Intern Med 2020) | Canada | Essential medicines free | Randomised | Adherence; blood pressure, HbA1c from charts | 395 vs 391 | Counts in the open paper; no repository found | R |
| 5 | Chandra, Flack, Obermeyer, QJE 2024 | U.S. Medicare | Birth month sets first-year drug budget | Natural experiment | Drug fills, mortality (claims) | — | Code only; claims need a government agreement (M) | R |
| 6 | Chandra, Gruber, McKnight, AER 2010 | U.S. | Copay increases for retirees | Difference-in-differences | Visits, drugs, hospital stays (claims) | — | openICPSR 112324; contents not seen | R |
| 7 | Brot-Goldberg et al., QJE 2017 | U.S., one firm | Free care replaced by a high deductible | Before/after | Spending (claims) | — | Not available | R |
| 8 | Shigeoka, AER 2014 | Japan | Cost-sharing falls at age 70 | Regression discontinuity | Use, mortality | — | openICPSR 112836; contents not seen | R, S |
| 9 | Han, Lien, Yang 2020 | Taiwan | Child subsidy ends at age 3 | Regression discontinuity | Claims | 410,000+ children | openICPSR 111421; raw claims restricted (M) | R |
| 10 | Tamblyn et al., JAMA 2001 | Canada (Quebec) | 25% coinsurance on prescriptions | Interrupted time series | Drug use, adverse events | 93,950 + 55,333 | Not available | R |
| 11 | Trivedi et al., NEJM 2010 | U.S. Medicare plans | Outpatient copays about doubled | Difference-in-differences | Visits, admissions | 899,060 | Not available | R |
| 12 | Ghana free-care trial (Ansah et al., PLoS Med 2009) | Ghana | Free primary care for children against user fees | Randomised | Haemoglobin (blood test), deaths, visits | 2,592 children | Counts in the open paper (anaemia 36 vs 37; deaths 5 vs 4); no data deposit | R |
| 13 | Seguro Popular (King et al., Lancet 2009) | Mexico | Encouragement to enrol in free public insurance | Cluster-randomised, 74 pairs | Out-of-pocket and catastrophic spending, use, self-reported health | 32,515 | **Open, no account**: https://doi.org/10.7910/DVN/P6NC0M , 17 unrestricted files, main file `ALL.tab` 53.6 MB. Terms: "made available without information on how it can be used"; contact the authors before use | C |
| 14 | Karnataka insurance experiment (Malani et al.) | India | Free insurance, sold insurance, sold plus cash, control | Randomised | Use, spending, health | 10,879 households | Small subset only: https://doi.org/10.7910/DVN/N7D9LS , CC0 | R, S |
| 15 | Indonesia insurance subsidy trial (Banerjee et al., AER 2021) | Indonesia | Premium subsidies | Randomised | Enrolment, claims | ~6,000 households | openICPSR 138701; contents not seen | R |
| 16 | Kenya malaria drug subsidy (Cohen, Dupas, Schaner, AER 2015) | Kenya | Randomised price of one disease's drug | Randomised | Purchases, test results, illness episodes | Not read | **Open, no account, CC0**: https://doi.org/10.7910/DVN/EQJPZT , 13 unrestricted files | C |
| 17 | Cohen and Dupas, QJE 2010 | Kenya | Randomised price of bed nets | Randomised | Uptake, use | — | No deposit found | S |
| 18 | Mali free-care trial (Sautmann and Dean) | Mali | Free primary care for children | Randomised | Illness, anthropometry | 1,649 children | World Bank Microdata catalogue 5683, "open access"; login step unconfirmed | R |
| 19 | Thailand 30 Baht (Gruber, Hendren, Townsend 2014) | Thailand | Copay cut to 30 baht | Difference-in-differences | Use, infant mortality | Provinces | openICPSR 113882; possibly code only | R, S |
| 20 | South Africa fee abolition (Tanaka 2014; Goldberg 2023) | South Africa | Fees removed for pregnant women and young children | Difference-in-differences | Child weight-for-age (measured) | — | **Open, no account, CC BY 4.0**: https://doi.org/10.7910/DVN/SIVYL2 | R |
| 21 | Nigeria HIV user fees (Ahonkhai et al., PLoS One 2020) | Nigeria | Fees introduced for HIV care | Before/after | Enrolment, adherence from pharmacy refills | 2,757 | **Open, no account, CC0**: https://doi.org/10.7910/DVN/6UZUSE | R |
| 22 | Kenya maternity fee removal | Kenya | Maternity fees removed | Cross-sectional | Facility delivery, spending | 2,156 women | By request | R |
| 23 | Uganda fee abolition (Xu et al. 2006) | Uganda | All fees removed at first-level facilities | Before/after | Use, catastrophic spending | National surveys | No replication file | R |
| 24 | Nicaragua premium subsidy (Thornton et al. 2010) | Nicaragua | Randomised premium subsidy | Randomised | Enrolment, use | 2,807 | None found | S |
| 25 | Vietnam voucher trial (Wagstaff et al. 2016) | Vietnam | Premium voucher, information | Cluster-randomised | Enrolment | 3,000 households | None found | S |

Reviews: Lagarde and Palmer (Cochrane 2011, user fees) and Luiza et al. (Cochrane 2015, caps and copayments for medicines) give narrative results and ranges, not counts per arm (R).

One figure in the subagent report was internally impossible (a confidence interval for MI FREEE total events that excluded its own estimate); it is left out here.

### 15.3 Philippines: insurance rules and data

| # | Source | What it holds | Access | Mark |
|---|---|---|---|---|
| 1 | PhilHealth premium schedule (Advisory 2025-0002) | 5% of income between a floor of PHP 10,000 and a ceiling of PHP 100,000 per month | PDF, text not machine-readable | S |
| 2 | PhilHealth "Benefits" page | Case rates and Z Benefits by disease, for example breast cancer PHP 1.4 million, prostate cancer PHP 100,000, haemodialysis PHP 6,350 per session for 90 days a year, HIV-AIDS PHP 58,500 a year | Open, https://www.philhealth.gov.ph/benefits/ | R |
| 3 | Konsulta primary care (Circular 2024-0013) | Capitation up to PHP 1,700 per person | PDF | S |
| 4 | No Balance Billing (Circular 2017-0017) | Applies by membership category and ward type | PDF | S |
| 5 | Statutory exclusions (RA 7875 as amended) | Older text excluded treatment of alcohol abuse or dependency, among others; current wording appears to rest on cost-effectiveness. Not confirmed against the consolidated law | PDF | S |
| 6 | PhilHealth Stats and Charts | 20 yearly PDFs, 2007 to first half of 2026; contents not read (text not machine-readable) | Open; needs manual extraction | R for the list |
| 7 | Quality Improvement Demonstration Study (QIDS) | Randomised: free PhilHealth for poor children under 6 against pay-for-performance against control, 30 districts in the Visayas; blood lead, haemoglobin, CRP, anthropometry | The 2008 design paper says data are public at qids.ph; that site did not load. Unconfirmed | R, unconfirmed |
| 8 | PhilHealth enrolment trial (Capuno et al. 2016; AEARCTR-0004977) | Premium voucher and information; enrolment 9.9% against 14.9% | Registry marks data as not public | R, S |
| 9 | Philippine National Health Accounts | Out-of-pocket share 44.4% (2023), 41.2% (2025) per secondary sources | PSA page 403 | S |
| 10 | Family Income and Expenditure Survey | Household health spending | Request through PSADA; terms unconfirmed | S |
| 11 | National Demographic and Health Survey 2022 | 69.7% of households are PhilHealth members; 58.1% in the lowest wealth fifth, 83.6% in the highest | DHS Program registration (M); pages 403 | S |
| 12 | Research papers on Philippine out-of-pocket spending | 907 indexed articles, titles only read | Open-access articles; data per paper | R |

Nothing at the level of a person or household was confirmed as openly downloadable for Philippine insurance.

### 15.4 Singapore: insurance rules and data

| # | Source | What it holds | Access | Mark |
|---|---|---|---|---|
| 1 | data.gov.sg API | `https://data.gov.sg/api/action/datastore_search?resource_id=...`; worked without a key; Singapore Open Data Licence 1.0 (use with attribution) | Open | R, C for one call |
| 2 | MediSave Accounts and Balances, Annual | 2006–2021, 16 rows: accounts, total balance, average balance, amount withdrawn. For example 2021: 3.8 million accounts, S$117.6 billion, average S$31,000, S$1,115 million withdrawn | Open, id `d_2ed23324aeac97609c4e16299ab05ffc` | C |
| 3 | MediShield Life claims, yearly amount and number | 2006–2025 | Open, id `d_4511072c18746b34019e93821ca89388` | R |
| 4 | Net MediSave withdrawals for premiums and for medical expenses | 2006–2025 | Open, ids `d_9a0386409cb1b92c96e29ed6af5cf5c9`, `d_37a6e0513655d15628899504c45d7e30` | R |
| 5 | MediFund applications and grants | Financial years 2006–2021 | Open | R |
| 6 | Policyholders, MediShield and Integrated Shield Plans | 2006–2021 | Open | R |
| 7 | CPF Board healthcare statistics | MediShield Life claims 2021–2025, for example 2025: 1,375,193 claims, S$1,668.2 million | Open, HTML and XLSX | R |
| 8 | MOH "Government Health Expenditure and Healthcare Financing" | Government health spending S$17,198.6 million in FY2023, 2.5% of GDP | Open, HTML, XLSX, PDF | R |
| 9 | MOH hospital bills and fee benchmarks | Fee benchmarks for about 2,180 surgical procedures; hospital fees for 21 procedures and 8 conditions; a file of past hospital bill amounts (not opened) | Open, https://www.moh.gov.sg/managing-expenses/bills-and-fee-benchmarks/hospital-bills-and-fee-benchmarks/ | R |
| 10 | MediShield Life premium and subsidy tables | Yearly premium by age from S$200 (ages 1–20) to S$2,826 (over 90); subsidies of 15–60% by age and income | Open | R |
| 11 | MediShield Life benefits, deductibles, pre-existing conditions | Claim limit S$200,000 per year; deductibles by ward class and age; Additional Premiums of 30% for 10 years for listed serious conditions; no one refused | Open | R; C for Additional Premiums |
| 12 | MediSave chronic disease programme | 23 conditions; yearly limits S$500 or S$700, rising to S$700 or S$1,000 on 1 January 2027 | Open | R |
| 13 | Healthier SG and National Steps Challenge | Small rewards: 1,500 Healthpoints (S$10) for a yearly check-in; points for steps | Open | R, S |
| 14 | National Population Health Survey | Reports only; no person-level access found for a private individual | PDF | R |

Cross-country, from the World Bank API (C): out-of-pocket spending as a share of current health expenditure, 2019 to 2023: Philippines 48.79, 44.56, 41.22, 44.63, 44.36; Singapore 28.39, 24.36, 23.47, 23.48, 25.42.

Pages 2 to 14 of the MOH resources listing remain unread: the paging happens inside the browser, so automated reads return page 1 each time.

### 15.5 What the main AI checked itself in this search

| Claim | Source checked | Result |
|---|---|---|
| Seguro Popular data: 17 files, none restricted, terms text | Harvard Dataverse record | Agrees |
| Kenya malaria subsidy data: 13 files, CC0, none restricted | Harvard Dataverse record | Agrees |
| `RandHIE` extract variables; no blood pressure | Rdatasets documentation page | Agrees; row count not stated there |
| RAND 1983 results on visits, blood pressure, vision | Europe PMC abstract, PMID 6355851 | Agrees |
| MediSave yearly dataset contents | Live data.gov.sg API call | Agrees |
| World Bank out-of-pocket share, Philippines and Singapore | Live World Bank API call | Agrees |
| MediShield Life Additional Premiums: 30% for 10 years | MOH page | Agrees |

### 15.6 Updated view of the gaps

| Gap | Best source found | Status |
|---|---|---|
| Effect of making people pay out of pocket | RAND experiment (randomised coinsurance); Oregon (covered against not covered, on disk) | RAND teaching extract is open and on disk since 2026-11-19 (manifest, file 9); the full files need an ICPSR account |
| Payment rules for one disease or drug | Kenya malaria subsidy (open data); MI FREEE, ACCESS, CLEAN Meds (counts only) | Kenya data open; on disk since 2026-11-19 (manifest, folder 11) |
| Out-of-pocket spending under free insurance | Seguro Popular (open data) | Open; on disk since 2026-11-19 (manifest, file 10); authors ask to be contacted before use |
| Insurance cost per person | Oregon survey (on disk); Illinois claims (on disk, cannot be linked to biometrics) | On disk |
| Insurance cost, Singapore | data.gov.sg yearly totals; MOH bill-size files | Open; country totals only |

The status column was brought up to date on 2026-11-22 (decision record, entry 158): when this section was written, the RAND extract, the Kenya files and the Seguro Popular files had not been downloaded yet. All three are on disk and have training and test copies. No result of the project uses them.
| Insurance cost, Philippines | PhilHealth PDFs; national health accounts | No person-level open data confirmed |
| Charging or excluding by habit | U.S. tobacco surcharge studies; none elsewhere | No open person-level data beyond BRFSS |

## 16. First search, merged from `Data sources explored.md` (2026-11-19)

The first, narrower search of 2026-11-19 was kept in a file of its own, `Data sources explored.md`. That file was merged into this one and removed. Kept here are the three parts that this catalogue did not already hold: the correction to the starting premise, the reading of the four starter sites, and the reference list of the first search. Its other parts (open sources, sources that are not open, data sets that intersect, options) described sources that sections 3 to 8 cover with later and fuller information, so they were dropped as duplicates. Nothing in this section was downloaded at the time; what was downloaded later is in `Data downloads/Download manifest.md`.

### 16.1 A correction to the starting premise

A measured chemical proves exposure, not cause. Cotinine (the nicotine marker) stays raised for only about 20 hours after exposure to tobacco smoke, so it measures recent exposure, not a lifetime of it ([Australian Bureau of Statistics, 2013](https://abs.gov.au/ausstats/abs@.nsf/Lookup/12A59D96A7020D6ACA257CBA001A4FCF?opendocument=)). The causal link comes from the study design: a randomised trial, or a cohort that is measured first and followed afterwards. The strongest sources below combine a laboratory measurement with one of those designs.

### 16.2 The four starter sites

| Site | What it is | Result |
|---|---|---|
| CDC, Preventing Chronic Disease article | Area-level study of chronic disease prevalence by zip code area, built on modelled survey estimates (CDC PLACES, from BRFSS) | Read. No laboratory measurements. Cross-sectional and area-level ([Benavidez et al., 2024](https://www.cdc.gov/pcd/issues/2024/23_0267.htm)). |
| NCI CDAS, PLCO lung dataset | Cancer screening trial, about 155,000 participants, 13 years of follow-up | Read. Not an open download: a project must be approved and data transfer agreements completed. Data dictionaries are public ([National Cancer Institute, n.d.](https://cdas.cancer.gov/datasets/plco/21/)). |
| PSA Data Archive, NDHS catalog | Philippine National Demographic and Health Survey microdata | Page refused automated access (HTTP 403). Search results show survey years 1998, 2003, 2008, 2013, 2017 and 2022, with 2003 and 2013 marked as public use files ([Philippine Statistics Authority, n.d.-a](https://psada.psa.gov.ph/catalog/NDHS)). Not confirmed: the access tier of the other years; whether any laboratory measurements exist. |
| PSA OpenSTAT API documentation | Philippine official statistics tables | Page refused automated access (HTTP 403). Search results show tables of registered deaths by age group, sex, region and cause for 2023 and 2024, with CSV and API access under an open licence that asks for source attribution ([Philippine Statistics Authority, n.d.-b](https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__1A__VS__DE/?tablelist=true)). These are counts per region, not per person. The API request format was not confirmed. |

### 16.3 References of the first search

The author lists marked "et al." and the volume, page and article numbers for White et al. and Yun et al. come from the AI's memory or partial search results, not from the pages themselves. Check them before citing.

Australian Bureau of Statistics. (n.d.). *Microdata: National Health Measures Survey*. https://www.abs.gov.au/statistics/microdata-tablebuilder/available-microdata-tablebuilder/national-health-measures-survey

Australian Bureau of Statistics. (2013). *Australian Health Survey: Users' guide, 2011–13* (Cat. No. 4363.0.55.001). https://abs.gov.au/ausstats/abs@.nsf/Lookup/12A59D96A7020D6ACA257CBA001A4FCF?opendocument=

Benavidez, G. A., Zahnd, W. E., Hung, P., & Eberth, J. M. (2024). Chronic disease prevalence in the US: Sociodemographic and geographic variations by zip code tabulation area. *Preventing Chronic Disease, 21*, Article 230267. https://www.cdc.gov/pcd/issues/2024/23_0267.htm

Food and Nutrition Research Institute. (n.d.). *Philippines Expanded National Nutrition Survey: 2018, 2019, & 2021: Clinical and health survey metadata documentation*. Department of Science and Technology. https://enutrition.fnri.dost.gov.ph/download.php?path=uploads%2F2018-19-21_Metadata_Documentation_CLINICAL.pdf&type=puf

Giné, X., Karlan, D., & Zinman, J. (2010). *Replication data for: Put your money where your butt is: A commitment contract for smoking cessation* [Data set]. American Economic Association. https://www.aeaweb.org/aej/app/data/2009-0213_data.zip

Jones, D., Molitor, D., & Reif, J. (2019). What do workplace wellness programs do? Evidence from the Illinois Workplace Wellness Study. *The Quarterly Journal of Economics, 134*(4), 1747–1791. https://doi.org/10.1093/qje/qjz023

National Bureau of Economic Research. (n.d.). *Oregon Health Insurance Experiment data*. https://www.nber.org/research/data/oregon-health-insurance-experiment-data

National Cancer Institute. (n.d.). *PLCO: Lung datasets*. Cancer Data Access System. https://cdas.cancer.gov/datasets/plco/21/

National Center for Health Statistics. (n.d.). *Public-use linked mortality files*. Centers for Disease Control and Prevention. https://www.cdc.gov/nchs/data-linkage/mortality-public.htm

National Heart, Lung, and Blood Institute. (n.d.). *Lung Health Study (LHS)*. BioLINCC. https://biolincc.nhlbi.nih.gov/studies/LHS/

Notley, C., et al. (2025). Incentives for smoking cessation. *Cochrane Database of Systematic Reviews*, Article CD004307. https://doi.org/10.1002/14651858.CD004307.pub7

Philippine Statistics Authority. (n.d.-a). *National Demographic and Health Survey*. PSA Data Archive. https://psada.psa.gov.ph/catalog/NDHS

Philippine Statistics Authority. (n.d.-b). *Deaths*. OpenSTAT. https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__1A__VS__DE/?tablelist=true

UK Data Service. (n.d.). *Health Survey for England, 2021*. https://datacatalogue.ukdataservice.ac.uk/studies/study/9319

White, J. S., Dow, W. H., & Rungruanghiranya, S. (2013). Commitment contracts and team incentives: A randomized controlled trial for smoking cessation in Thailand. *American Journal of Preventive Medicine, 45*(5), 533–542. https://doi.org/10.1016/j.amepre.2013.06.020

World Health Organization. (n.d.). *Alcohol-attributable fractions (%), by cause of death, by country*. Global Health Observatory. https://www.who.int/data/gho/data/indicators/indicator-details/GHO/alcohol-attributable-fractions-all-cause-deaths-(-)

Yun, S., et al. (2022). The Korea National Health and Nutrition Examination Survey data linked cause of death data. *Epidemiology and Health, 44*, Article e2022021. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9117103/
