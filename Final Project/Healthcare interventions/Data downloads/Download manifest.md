# Download manifest

Final project, Probability for AI. One row per downloaded file.

## Training and test copies

On 2026-11-19 the files in this folder were hashed and 36 data files were copied into training and test sets in `../Data splits`. The rule, the checks and the limits are in `../Data pipeline/README.md`. Every file of this folder has a tag in `../Data splits/file_tags.csv` and a SHA-256 in `../Data splits/originals.sha256`. The pipeline only reads this folder. This manifest is the one file here that is not hashed, because it changes.

Analysis code does not open this folder: the files here hold the test rows as well.

## How files are placed and tagged

- Each download goes in its own sub-folder of this folder, named after the source.
- Files are kept exactly as downloaded. Archives are extracted into the same sub-folder. Cleaned or combined copies go elsewhere, never over the original.
- Every file gets a row in the table below. The row is written when the file arrives.
- Terms of use are accepted by the student, not by the AI.
- All data below is real (not simulated).

## Files

Downloaded on 2026-11-19 at about 11:51 by the AI (Claude) with `curl`, after the student chose "Download shortlist files".

| # | Sub-folder and file name | Size (bytes) | Source (organisation) | URL it came from | Terms or licence | SHA-256 (first 16 characters) |
|---|---|---|---|---|---|---|
| 1 | `Chamie 2021 Uganda (Harvard Dataverse)/dataverse_files.zip` | 130,355 | Harvard Dataverse; depositor G. Chamie, University of California, San Francisco | https://dataverse.harvard.edu/api/access/dataset/:persistentId/?persistentId=doi:10.7910/DVN/PXCL0W&format=original | CC0 1.0 | `4ca3ddb9da86cdb7` |
| 1a | `Chamie 2021 Uganda (Harvard Dataverse)/aim3trial_final.dta` (extracted from file 1) | 1,109,244 | same | same | same | not computed |
| 1b | `Chamie 2021 Uganda (Harvard Dataverse)/IBIS Health AIM3 Data Dictionary_12apr2021_PLOSupload.xlsx` (extracted from file 1) | 42,836 | same | same | same | not computed |
| 2 | `NHANES 2017-2018 (CDC NCHS)/COT_J.xpt` | 318,880 | U.S. CDC, National Center for Health Statistics | https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/COT_J.xpt | U.S. government public data; no terms shown at download | `a36faa8b31578e4f` |
| 3 | `NHANES 2017-2018 (CDC NCHS)/BIOPRO_J.xpt` | 2,106,080 | same | https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/BIOPRO_J.xpt | same | `5bcd5722c1892883` |
| 3a | `NHANES 2017-2018 (CDC NCHS)/DEMO_J.xpt` (downloaded by the student on 2026-11-19 at 15:29, at the AI's suggestion of the address) | 3,412,720 | same | https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DEMO_J.xpt (address given by the AI; the student's browser download is not recorded by the AI) | same | `c0b46e0345ea1940` |
| 4 | `NHANES 2017-2018 (CDC NCHS)/NHANES_2017_2018_MORT_2019_PUBLIC.dat` | 449,623 | same | https://ftp.cdc.gov/pub/Health_Statistics/NCHS/datalinkage/linked_mortality/NHANES_2017_2018_MORT_2019_PUBLIC.dat | same | `42989d4fe35754d6` |
| 5 | `Illinois Workplace Wellness Study (GitHub)/illinois-wellness-data.zip`, extracted into the folder `reifjulian-illinois-wellness-data-d94e43c` beside it (238 entries; commit `d94e43c`) | 12,533,962 | GitHub repository of J. Reif; study by D. Jones, D. Molitor and J. Reif | https://api.github.com/repos/reifjulian/illinois-wellness-data/zipball (repository: https://github.com/reifjulian/illinois-wellness-data) | CC0 1.0 plus terms of use, accepted by the student on 2026-11-19: no investigation of specific research subjects; report any identity discovered by accident; cite Jones, Molitor and Reif (2019), *Quarterly Journal of Economics*, 134(4), 1747–1791 | `da892c450534b221` |

File 5 was downloaded on 2026-11-19 at about 11:56, after the student accepted the terms.

### Downloaded by the AI on 2026-11-19 at about 13:03

Downloaded with `curl` after the student chose to download the three open cost-sharing datasets.

| # | Sub-folder and file name | Size (bytes) | Source (organisation) | URL it came from | Terms or licence | SHA-256 (first 16 characters) |
|---|---|---|---|---|---|---|
| 9 | `RAND HIE teaching extract (Rdatasets)/RandHIE.csv` | 6,105,888 | Rdatasets collection (V. Arel-Bundock), copy of the `RandHIE` data in the R package `sampleSelection`; original data: RAND Health Insurance Experiment (Newhouse, ICPSR 6439), as prepared for Cameron and Trivedi (2005), *Microeconometrics* | https://vincentarelbundock.github.io/Rdatasets/csv/sampleSelection/RandHIE.csv | No terms shown at download; the licence of this copy was not read | `ee37d1f769532423` |
| 10 | `Seguro Popular Mexico (Harvard Dataverse)/dataverse_files.zip`, extracted beside it (17 files, 114,264,896 bytes extracted) | 29,603,883 | Harvard Dataverse; King, Gakidou, Imai, Lakin, Moore, Nall, Ravishankar, Vargas, Téllez-Rojo, Hernández Ávila, Hernández Ávila and Hernández Llamas | https://dataverse.harvard.edu/api/access/dataset/:persistentId/?persistentId=doi:10.7910/DVN/P6NC0M&format=original | The record says: "This dataset is made available without information on how it can be used", and asks users to contact the dataset contact before use. No licence is granted in the record | `9362d4d186992af2` |

The archive `replicatelancet.tar.gz` inside folder 10 (R code) was not extracted, and the two `.RData` files were not loaded.

### Downloaded by the student in the browser on 2026-11-19

The student gave the URL for each. Sizes and file counts were measured by the AI after the folders appeared. Hashes were not computed.

| # | Sub-folder | Files | Source (organisation) | URL given by the student | Terms or licence |
|---|---|---|---|---|---|
| 5c | `Illinois Workplace Wellness Study paper (QJE 2019)/WHAT DO WORKPLACE WELLNESS PROGRAMS DO_ EVIDENCE FROM THE ILLINOIS WORKPLACE WELLNESS STUDY.pdf` (downloaded by the student on 2026-11-19 at 21:12 from the journal's site; moved into this sub-folder by the AI; the student's download address held an access token and is not recorded) | 1,432,344 | Oxford University Press, *The Quarterly Journal of Economics* | https://doi.org/10.1093/qje/qjz023 | Journal article under the publisher's copyright; kept for reading; not to be redistributed or committed | `9eef1e0b297850cf` |
| 6 | `I2Q - Dataverse Files/` | 16 files: one data file `data/I2Q_Tables_Data.dta` (100,958 bytes), `ReadMe.pdf`, three Stata `.do` scripts, eleven Stata add-on files in `ado/` | Harvard Dataverse; Anderson, Horn, Karlan, Kowalski, Sindelar and Zinman ("In It To Quit") | https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/T2HN28 | CC0 1.0 according to the Dataverse record (reported by a subagent; not re-read) |
| 7 | `113767-V1/` | 9 files: six `.dta` data files in `Smoking-Cessation--CARES----edited/data---edited/`, one `.do` script, a README PDF, `LICENSE.txt` | openICPSR project 113767, American Economic Association; Giné, Karlan and Zinman (CARES, Philippines) | https://www.openicpsr.org/openicpsr/project/113767/version/V1/view?path=/openicpsr/113767/fcr:versions/V1&type=project | From `LICENSE.txt`: Creative Commons Attribution 4.0 for data, Modified BSD for code; copyright 2010 American Economic Association |
| 8 | `oregon_puf/` | 85 files in `OHIE_Public_Use_Files/` (nine `.dta` data files, twelve PDF guides and codebooks, Stata replication code), plus 29 files in `__MACOSX/` that the archive tool adds and that hold no data | National Bureau of Economic Research; Oregon Health Insurance Experiment | https://www.nber.org/research/data/oregon-health-insurance-experiment-data | NBER terms accepted by the student: no identifying or contacting subjects, no commercial use, cite the data |

| 11 | `Kenya malaria subsidy (Harvard Dataverse)/` (downloaded as two folders, `dataverse_files/` and `dataverse_files (1)/`, merged by the AI on 2026-11-19 at the student's request) | 13 files after the merge; see below | Harvard Dataverse; Cohen, Dupas and Schaner (Kenya malaria drug subsidy trial) | https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/EQJPZT | CC0 1.0 according to the Dataverse record (checked by the AI earlier through the Dataverse API) |

None of the Stata scripts or add-on files in these folders was run.

**Comparison of the two Kenya folders** (SHA-256 of every file, computed on 2026-11-19)

- Ten files have the same name in both folders, and each pair is byte-for-byte identical: the six data files (`ACT_*_FINAL_pub.dta`) and the four Stata scripts (`.do`).
- Only in `dataverse_files/`: the sub-folder `Price Subsidies Dataverse/` with `adofiles.zip` (four Stata add-on files) and `Price Subsidies Dataverse Files.zip`.
- Only in `dataverse_files (1)/`: `Price Subsidies Readme.pdf`.
- `Price Subsidies Dataverse Files.zip` holds the same six data files, the same four scripts and the same Readme PDF (each identical to the loose copy), plus the four add-on files. So that one archive alone contains everything in both folders.
- The Dataverse record lists 13 files; all 13 are present across the two folders.
- Nothing was moved, merged or deleted in that comparison step.

**Merge of the two Kenya folders** (2026-11-19, at the student's request)

- `dataverse_files/` was renamed `Kenya malaria subsidy (Harvard Dataverse)/`.
- `Price Subsidies Readme.pdf` was moved into it from `dataverse_files (1)/`.
- Each of the ten remaining files in `dataverse_files (1)/` was compared byte for byte with its copy in the merged folder; all ten were identical, and only then deleted. The empty folder was removed.
- Check: the set of SHA-256 hashes of all files was the same before the merge (13 different contents in 23 files) and after it (13 different contents in 13 files). No content was lost.
- The merged folder holds the six data files, four Stata scripts, the Readme PDF, and the sub-folder `Price Subsidies Dataverse/` with `adofiles.zip` and `Price Subsidies Dataverse Files.zip`. That last archive still repeats the data, scripts and Readme inside it; it was kept because it is an original download.

## What each file contains (after opening)

Opened on 2026-11-19 with pandas in the student's Python environment (`.venv-3.14`). Counts below were computed from the files.

**File 1a, `aim3trial_final.dta`** (Stata format; the Dataverse listing names it `aim3trial_final.tab`, and the original-format download gives `.dta`)

- 524 rows (one per participant), 261 columns.
- `studygroup`: Control 180, Incentive 172, Deposit 172.
- `Mo3Mo6retest` (retested at both 3 and 6 months): Control 33 of 180, Incentive 89 of 172, Deposit 28 of 172. These equal the published counts.
- `BLdeposit` (made a deposit at baseline): 24 of 172 in the Deposit group. This equals the published count.
- Also holds baseline survey answers, including self-reported smoking (`smoke`, `currentlysmoke`) and alcohol (`consumealcohol`, `numdrinks`), and parish and village names.

**File 1b**: the data dictionary. Not opened yet.

**File 2, `COT_J.xpt`** (SAS transport format)

- 7,936 rows, 5 columns: `SEQN`, `LBXCOT`, `LBDCOTLC`, `LBXHCT`, `LBDHCTLC`.
- `LBXCOT` (serum cotinine) is present for 7,101 people.

**File 3, `BIOPRO_J.xpt`** (SAS transport format)

- 6,401 rows, 41 columns, including `SEQN`, `LBXSATSI` (ALT), `LBXSASSI` (AST), `LBXSGTSI` (GGT).

**File 3a, `DEMO_J.xpt`** (SAS transport format; demographics)

- 9,254 rows, 46 columns. Every `SEQN` is in the mortality file, and the mortality file has the same number of rows.
- Read from the column labels only: gender (`RIAGENDR`), age in years at screening (`RIDAGEYR`), race and Hispanic origin, education, marital status, household size, income-to-poverty ratio (`INDFMPIR`), the survey weights (`WTINT2YR`, `WTMEC2YR`) and the survey design columns (`SDMVPSU`, `SDMVSTRA`).
- No value of this file was tabulated on the whole file. It was added after the split was accepted, so only its training copy is read.

**File 4, mortality file** (fixed-width text)

- 9,254 rows.
- `ELIGSTAT`: 5,809 eligible adults, 3,398 under 18 (not released), 47 ineligible.
- `MORTSTAT`: 5,664 assumed alive, 145 assumed deceased.
- Longest follow-up from the exam (`PERMTH_EXM`): 37 months.
- Joined to file 2 on `SEQN`: 5,168 eligible adults have a cotinine value, and 115 of them are recorded as deceased.
- Column positions used to read the file: `SEQN` 1–6, `ELIGSTAT` 15, `MORTSTAT` 16, `UCOD_LEADING` 17–19, `PERMTH_INT` 43–45, `PERMTH_EXM` 46–48. These positions were first taken from the AI's memory. On 2026-11-19 they were compared with the NCHS read-in program `R_ReadInProgramAllSurveys.R` (read through the fetch tool) and are the same; that program also has `DIABETES` at 20 and `HYPERTEN` at 21.

**File 5, Illinois Workplace Wellness Study** (CSV and Stata copies of six datasets, with codebooks)

- Each of the six CSV files has 4,834 rows. In each, `treat` is 1 for 3,300 people and 0 for 1,534. These equal the published group sizes.
- `biometrics.csv` (97 columns): measured values by year 2016, 2017, 2018, such as `bmi`, `diastolic`, `glucose`, `hdl`, `height`, plus activity and anxiety answers.
- `claims.csv` (58 columns): insurance coverage months, spending indicators, diagnoses (diabetes, hypertension, hyperlipidemia), doctor and hospital visits, by period.
- `participation.csv` (21 columns): screening and wellness-activity completion, salary quartile, job class.
- `firm_admin.csv` (27 columns): sick leave, gym visits, promotion, salary, termination.
- `online_surveys.csv` (93 columns): self-reported smoking (`cursmk`), drinking (`drink`, `drinkhvy`), health and others, by survey year.
- `marathon.csv` (9 columns): marathon participation.
- The six files cannot be linked to each other. The repository's `documentation/README.md` says so: "The datasets include a limited number of demographic variables and cannot be linked" (read on 2026-11-19). One person's measured health therefore cannot be matched to that person's claims.
- The files do not all list people in the same order (found on 2026-11-19 from the training copies, by `Analysis/03 Effectiveness measures/list_effectiveness_measures.py`). The same row numbers were taken from every file as training rows, and the number of eligible people (`treat` = 1) among them differs by file: 2,635 in `participation`, 2,646 in `biometrics`, 2,638 in `claims`, 2,643 in `firm_admin`, 2,643 in `marathon`, 2,656 in `online_surveys`. If two files had the same order, these numbers would be equal. `firm_admin` and `marathon` have equal numbers, which fits a shared order and does not prove it. Consequence: the test rows of one file are other people than the test rows of another file, so each file has a test set of its own. No attempt was made to match people across files.
- **What the programme was** (from the paper itself, Jones, Molitor and Reif, 2019, pages 1754 to 1766 of the PDF listed as file 5c; read by the AI on 2026-11-19; an earlier version of this note came from a fetch-tool summary).
  - **Who:** 12,459 benefits-eligible employees of one university campus were invited; the 4,834 who completed a baseline survey were enrolled and assigned by chance to control (1,534) or treatment (3,300). Everyone was paid a gift card for the baseline survey. Contact with the control group was kept to a minimum afterwards.
  - **Step 1:** an on-site biometric screening and, a few days later, an online health risk assessment (HRA), in August and September 2016. Only people who completed both could go on to step 2.
  - **Step 2:** one wellness activity in the fall and another in the spring. Named for the fall: in-person classes on chronic disease management, weight management, tai chi, physical fitness, financial wellness and healthy workplace habits; a tobacco quitline; an online, self-paced wellness challenge. The spring set is described as similar. Classes ran 6 to 12 weeks, and a class generally counted as completed at three quarters of its sessions.
  - **Rewards:** by treatment sub-group, $0, $100 or $200 for completing both the screening and the HRA in the first year, and $25 or $75 for each completed activity, at most one per semester: six sub-groups, $50 to $350 for a full first year. Each participant was told their own amounts in private. Paid time off to take part was part of the programme. Assignment was equally likely for everyone and was balanced within strata of job class, sex, age, salary quartile and race.
  - **Second year (August 2017 to July 2018):** the same structure with smaller rewards; a last screening in 2018.
  - **Control group:** not offered the programme. Both groups were invited to the follow-up surveys and to the screenings of 2017 and 2018, which is why the control group has measured values in those years and none in 2016. The paper notes that this gave the control group a partial treatment from 2017 on.
  - **Claims:** available for the 67% of employees in the university's most popular health plan. Spending is the total due to providers, including what the insurer and the person paid. Before: July 2015 to July 2016. After: August 2016 to July 2017. The authors weight average spending by months covered.
  - **The authors' analysis:** the outcome is compared between the two groups (the effect of being assigned, whether or not the person took part), without controls, with strata, or with controls chosen from earlier values; ordinary standard errors without clustering, because individuals were assigned; corrections for testing many outcomes, by families of outcomes; and the effect of taking part estimated by dividing by the share who completed the first-year HRA.
  - The public files say whether an activity was completed, not which one, and do not hold the sub-group or the reward amounts.
- That README counts "five datasets" but lists six; six files are present.
- The CSV files are not exact copies of the Stata files: same rows, columns and missing cells, but values differ by up to a relative 3.3e-05 in `biometrics` (4.8e-07 in `claims`, 5.0e-07 in `firm_admin`, none in the other three). The Stata files are the ones copied into the training and test sets (found on 2026-11-19).
- Only the first 45 column names of each file were read. The codebooks were not read.

**Folder 6, "In It To Quit"** (`I2Q_Tables_Data.dta`)

- 311 rows (one per participant), 27 columns.
- `treatment`: Control 103, Rewards Only 107, Commitment 42, Pre-commitment 59.
- `urine_2m_pass` (passed the urine test at 2 months): Control 8 of 103, Rewards Only 11 of 107, Commitment 6 of 42, Pre-commitment 8 of 59.
- `urine_6m_pass`: Control 2 of 103, Rewards Only 5 of 107, Commitment 1 of 42, Pre-commitment 5 of 59.
- Also holds age, sex, income band, education, race, nicotine dependence band, counselling sessions and prescriptions.
- The earlier catalogue said outcomes were measured at 2, 6 and 12 months. This file has 2 and 6 months only.

**Folder 7, CARES, Philippines** (six Stata files)

- `cares6m.combined4_preanalysis.dta`: 2,653 rows, 256 columns. `group3` has three values, labelled in the file as `0` (792 people), `0: CARES` (1,090) and `1: CUES` (771). Read without labels, `group3` is coded 0, 1, 2, and the file's label set is keyed 1, 2, 3, so the labels shown are shifted by one. The code 0 is the control group (628 of its 792 people are labelled "2: CONTROL" in the separate `group` variable), code 1 is the group offered CARES (equal to `treatment` = 1), and code 2 is the group given cue cards. This was confirmed on 2026-11-19 from the data and from the replication script, which was read, not run. The README PDF lists which file feeds which table and does not define the groups.
  - Took up the CARES contract (`takeup`): 122 of the 1,090 offered it.
  - Found for the follow-up (`found`): 538, 557 and 511 in the three groups.
  - Passed the urine test (`passedtest`) among those found: 71, 109 and 76. `passedtest` is missing for 1,130 people.
- `cares1yr_preanalysis.dta`: 2,000 rows, 268 columns, same three groups (616, 781, 603). Took up CARES: 83 of 781. Passed the urine test: 51, 76 and 60. `passedtest` is missing for 774 people.
- `cares6m.combined3_preanalysis.dta`: 2,653 rows, 254 columns; not compared with the `combined4` file.
- `cares_deposit.dta` (3,405 rows), `cared_deposit_formerge.dta` (3,282 rows), `cares_deposit_final.dta` (2,210 rows): deposit records (amounts, dates, balances).
- Baseline survey answers include cigarettes per day and wanting to quit.
- `caresid` is not a person number on its own: numbering restarted in a second recruitment batch, so 803 values are on two rows in the 6-month files and 366 in the 1-year file. Together with `old_new` it differs on every row. All 2,000 people of the 1-year file are among the 2,653 of the 6-month files (found on 2026-11-19 while building the split).
- Many people were not found at follow-up, so a model must state how missing tests are treated.
- The replication script builds sampling weights by recruitment phase before it makes the paper's tables. The counts above are unweighted.

**Folder 8, Oregon Health Insurance Experiment** (nine Stata files)

- `oregonhie_descriptive_vars.dta`: 74,922 rows, 22 columns. `treatment` (selected in the lottery): 29,834 selected, 45,088 not selected. `postn_death`: 596 dead, 74,326 alive (2008 and 2009, from vital statistics). Keys: `person_id`, `household_id`.
- `oregonhie_inperson_vars.dta`: 20,745 rows, 89 columns; joins to the descriptive file on `person_id` (all 20,745 matched). Measured values: `bp_sar_inp` and `bp_dar_inp` (blood pressure, average of three readings), `chl_inp` and `hdl_inp` (cholesterol, dried blood spot), `a1c_inp` (haemoglobin A1C, dried blood spot), `bmi_inp`. About 12,200 people have each value: for example, systolic blood pressure for 6,368 selected and 5,820 not selected.
  - Also: `smk_curr_inp` (current smoking, self-reported: 4,095 every day, 1,160 some days, 6,970 not at all), `any_oop_spending_inp`, `owe_inp`, `borrow_inp`, insurance status, diagnoses before and after the lottery, medication.
- `oregonhie_survey12m_vars.dta`: 74,922 rows, 150 columns. Out-of-pocket costs by type and in total (`cost_tot_oop_12m`), money owed, borrowing, whether needed care was received and whether cost was the reason it was not, insurance type.
- `oregonhie_stateprograms_vars.dta`: 74,922 rows, 36 columns. Medicaid enrolment and months enrolled; food and cash assistance.
- `oregonhie_ed_vars.dta`, `oregonhie_patterns_vars.dta`, `oregonhie_survey0m_vars.dta`, `oregonhie_survey6m_vars.dta`, and the voting file: present, not opened.
- From the starting guide in the folder (`ohie_startguide.pdf`, read on 2026-11-19):
  - Every dataset links to the others on `person_id`. `treatment` is only in the descriptive file.
  - Being selected in the lottery gave the chance to apply for Medicaid; it is not the same as being covered. Enrolment is in the state programs file.
  - Selection was random only given the number of household members on the lottery list (`numhh_list`), so any comparison of selected against not selected must account for `numhh_list`. Households, not individuals, were selected (`household_id`).
  - The mail and in-person surveys have weights (`weight_6m`, `weight_12m`, `weight_total_inp`). The counts above are unweighted.
  - The in-person file "contains only the variables necessary to replicate the analysis in Baicker et al (2013)".
- The full user guide and the codebooks were not read.

**File 9, `RandHIE.csv`** (RAND Health Insurance Experiment, teaching extract)

- 20,190 rows and 46 columns. Each row is one person in one study year (`zper` is the person, 5,912 different people; `year` is 1 to 5).
- `coins` (coinsurance rate, the share of the bill the person pays): 0 for 10,997 rows, 25 for 4,065, 50 for 1,401, 95 for 2,653, 100 for 1,074. The value 100 is not among the plans described in the published summaries that were read (free, 25%, 50%, 95%); what it stands for was not looked up.
- `idp` (individual deductible plan): 1 for 5,249 rows.
- Spending in dollars by type (`outpdol`, `drugdol`, `inpdol`, `meddol` and others), visits (`mdvis`), hospital admissions (`totadm`), health measures (`ghindx` general health index, `mhi` mental health index, `disea` number of chronic diseases, self-rated health), age, sex, income, education.
- `ghindx` is missing for 5,223 rows, including every row with `coins` = 100.
- The health columns (`ghindx`, `mhi`, `disea`, `physlm`, `hlthg`, `hlthf`, `hlthp`) hold one value per person (found on 2026-11-19 from the training copy): among the 4,483 training persons with more than one study year, none has a value that changes between years. `income` is fixed in the same way; age, spending and visits change from year to year. The package documentation, read on 2026-11-19, does not say when these health values were taken. Until that is known they cannot be read as results of the insurance plan. The averages of the general health index by coinsurance rate that were computed before the split (table below) therefore do not show an effect of the plan.
- The column meanings were checked on 2026-11-19 against the documentation of the R package `sampleSelection` (https://vincentarelbundock.github.io/Rdatasets/doc/sampleSelection/RandHIE.html), read through the fetch tool.
- No blood pressure and no habit variables (smoking, alcohol) are in this extract.
- Unweighted averages per row, by `coins` (0, 25, 50, 95): doctor visits 3.12, 2.79, 2.56, 2.11. These are raw averages over rows, not the experiment's published estimates.

**Folder 10, Seguro Popular, Mexico**

- `ALL.dta`: 32,515 rows (one per household: `id_hogar` has 32,515 different values) and 647 columns. `treatment`: 16,259 in treatment clusters, 16,256 in control clusters. 100 clusters, 50 per group, which is 50 matched pairs.
- Baseline answers and follow-up answers are in the same row; follow-up columns end in `_T2`. Most columns are named by survey question code (for example `P08D01`), so the questionnaire is needed to read them.
- `hh_healthins_T2` (household has health insurance at follow-up): 9,470 yes, 14,687 no, 8,358 missing.
- `clustmatchlist.dta`: 100 rows, the matched pairs (`clust_match`).
- `combined6statesfinal.dta`: cluster demographics. Other files compare the study clusters with all health clusters.
- The English questionnaire is a `.doc` file and the codebooks are in Spanish. Neither was read, so the spending variables were not identified in this step.
- From `README.txt`: the published analysis used multiple imputation for missing answers.

**Folder 11, Kenya malaria drug subsidy trial** (six Stata files; read before the merge from `dataverse_files/`, now `Kenya malaria subsidy (Harvard Dataverse)/`)

- `ACT_AllMain_FINAL_pub.dta`: 2,789 rows (one per household, `householdid`), 81 columns.
  - `coartemprice` (the randomly assigned price of the malaria drug, in Kenyan shillings): 40 for 722 households, 60 for 945, 100 for 942, 500 for 180.
  - Rapid diagnostic test vouchers (`rdt_any`): 1,625 households received one, 1,164 did not; among those who did, free (490), at 15 shillings (685), or at 15 shillings with a rebate (450).
  - `sought_treat` (sought treatment at a drug shop with vouchers, from shop logs): 1,139 yes.
  - `rdt_pos` (first rapid test positive): 606 positive, 264 negative, missing for 1,919.
  - Voucher use by age group, baseline household answers.
- `ACT_IllLvlMainWithMalProbs_FINAL_pub.dta`: 7,051 rows (illness episodes), 106 columns: where care was sought, tests taken, drugs taken.
- `ACT_PharmLogPos_FINAL_pub.dta`: 11,156 rows of shop log records.
- `ACT_HHFollowUp_All_FINAL_pub.dta`: 3,032 rows with symptoms and test results. 254 of its 2,660 household numbers are not in the main file (found on 2026-11-19).
- `ACT_BaselineMal_FINAL_pub.dta`: 4,281 rows of baseline malaria episodes with drug cost (`antimal_cost`).
- `ACT_NonProjectTxns_FINAL_pub.dta`: 2,118 rows of other drug purchases.
- Which price is the unsubsidised one, and what the outcome definitions are, is in the Readme PDF, which was not read.

## Numbers computed from whole files before the split

These numbers were computed on 2026-11-19 from whole original files, before the training and test copies existed. They matter for the locked test sets: a total for a whole file is the training total plus the test total (see `../Data pipeline/README.md`, section 6).

| Dataset | Computed from the whole file |
|---|---|
| Uganda | retested at both visits, by arm (33/180, 89/172, 28/172); deposits made (24/172) |
| In It To Quit | passed the urine test at 2 and at 6 months, by arm |
| CARES | take-up, found at follow-up, took the test, passed the test, by group, at 6 and 12 months |
| RAND extract | averages of spending, doctor visits, hospital admissions and the general health index by coinsurance rate; the manifest shows the visit averages only |
| Oregon | group sizes; 596 deaths in total; people with a blood-pressure measurement by lottery group; smoking status in total; one table of smoking status by lottery group, which appeared only in tool output and is not repeated anywhere |
| NHANES | 145 deaths among 5,809 eligible adults; 115 deaths among the 5,168 eligible adults with a cotinine value; longest follow-up 37 months |
| Seguro Popular | group sizes; households with health insurance at follow-up in total, not by group |
| Kenya | arm sizes; totals, not by price, of households that sought treatment, voucher use by age group, tests used, first tests positive |
| Illinois | group sizes only |

For most files, the number of filled cells per column was also computed, and for the Uganda file the number of different values per column.


## Findings made while building the split

Findings about CARES, Illinois, Kenya and the NHANES column positions are written with those files above. Three more:

- **Oregon.** 66,385 households. Lottery result and household size on the list are the same for all members of every household. The share of people selected is 34.5%, 57.2% and 88.6% for 1, 2 and 3 household members on the list, which fits the starting guide's statement that selection was random only given that number.
- **RAND extract.** The extract has no family number. People with the same site, plan, family income and the two family-level offers (`mdeoff`, `pioff`) form 1,898 family-like groups for 5,912 people. A published description of a related analysis file speaks of "about 2,000 households" for more than 5,800 people; that figure was reported by a search subagent and not re-read. Only one person whose family size is above 1 in every year is alone in a group.
- **Seguro Popular.** 100 clusters in 50 pairs, each pair with one treated cluster. The treatment column of the household file equals the pair list for all 32,515 households. `cluster_T2` differs from `cluster` on every row (another coding) and is not used.

## Not downloaded

Earlier failed attempt by the AI, for the record: the Kenya dataset needs a Dataverse guestbook response; the student downloaded it (folder 11).

Nothing from the shortlist is outstanding. Earlier failed attempts by the AI, for the record:

| File | What happened |
|---|---|
| Anderson et al. 2021 ("In It To Quit") | The Dataverse server required a guestbook response. The student downloaded it (folder 6). |
| CARES, Philippines | The AEA link redirects to openICPSR, which refused automated access (HTTP 403). The student downloaded it (folder 7). |
| Oregon Health Insurance Experiment | The download link redirects to an NBER login page. The login page that was saved in place of the zip was deleted. The student downloaded the data (folder 8). |
