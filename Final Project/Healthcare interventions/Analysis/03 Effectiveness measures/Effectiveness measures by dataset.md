# Measures for calculating or inferring the effect of a lever

Made by `list_effectiveness_measures.py` on the training copies. The list of columns and its sorting are in `measures.py` and were written by the AI (Claude) from the column labels and the documentation named below.

- **Computed:** whether each listed column exists; how many training rows have a value in it; sizes of the groups the studies formed; what those sizes can show; one check on the RAND extract.
- **Not computed:** any value, average or share of an outcome column, in total or by group.
- **Withheld:** for 20 columns the number of filled cells is in effect an outcome count, because the cell is filled only for people who did something (came back, opened an account, took a test). The script computes these counts and the AI saw them; they are written as "withheld" here and in the CSV file, and the student can ask for them.
- **For the other columns measured after the lever**, the number of filled cells tells how many people have that measure (for example how many answered a follow-up survey), over all study groups together.
- **Not read:** any test copy, and any file in `Data downloads`. Test-set group sizes come from the tags (unit tables and row maps).
- **"Present"** means the cell is not empty. A cell can hold a code for "no answer" and still count as present. Listed text columns where some cells hold only a dot: `c3d_med1_full_dose` in `ACT_NonProjectTxns_FINAL_pub.csv`, 16 cells.

## 1. Words used

| Word | Meaning here |
|---|---|
| lever | what the study changed for some people and not for others, by chance |
| taken up | whether a person took what was offered |
| habit | the behaviour itself (retesting, not smoking, exercising) |
| health | state of health |
| cost | money: to the person, to the payer, or of the programme |
| access | reaching and using care |
| quality | whether the care was the right care, or was rated well |
| record | from clinic, shop, claims, employer, state or death records |
| test | laboratory test or measuring device |
| reported | the person's own answer |
| mixed | calculated by the study team from more than one kind of source |
| before, after | measured before or after the lever was applied |
| unknown | one value per person, and the documentation does not say when it was taken |

## 2. How an effect is calculated from these measures

These apply to any dataset where chance decided who got the lever.

1. **Difference in chances.** Chance of the outcome with the lever minus the chance without it. For amounts such as spending or blood pressure: difference in averages.
2. **Ratio of chances.** The same two chances divided.
3. **People offered per extra success** = 1 / difference in chances.
4. **Cost per extra success** = cost of the lever per person offered / difference in chances.
5. **Effect per step of the lever**, where the lever has levels (four drug prices in Kenya, five coinsurance rates in RAND).
6. **Effect of what was actually received**, when only the offer was random = difference in the outcome by offer / difference in receiving it by offer. It needs the assumption that the offer changes the outcome only through receiving the thing.
7. **In the course's words:** two stories. Story "no effect": one chance for everyone. Story "effect": each group has its own chance. Both are scored (log10 likelihood, higher is better) on the locked test set. A story is calibrated if the chances it states match the shares seen in the test set.

An effect can only be **inferred**, with more assumptions, when groups were not formed by chance (smokers and non-smokers), when a short-run measure stands in for long-run health, or when one study's result is carried to another population.

## 3. Which lever has measures of which kind

Each cell: listed columns measured **after** the lever, as "from records or tests + reported or mixed". In brackets: columns of the same kind measured **before** the lever. A dash means none is listed.

| Dataset | Kind of lever | Habit | Health | Cost | Access | Quality | Work |
|---|---|---|---|---|---|---|---|
| Uganda HIV retesting trial (Chamie et al., 2021) | reward for a healthy action; own money at stake, lost on failure (self-chosen penalty) | 3 + 8 (7 before) | – | 2 + 0 (2 before) | 0 + 0 (2 before) | – | – |
| In It To Quit, U.S. Medicaid smokers (Anderson et al., 2021) | reward for a healthy action; own money at stake, lost on failure (self-chosen penalty) | 2 + 0 (7 before) | – | – | 2 + 0 | – | – |
| CARES commitment contract, Philippines (Giné, Karlan and Zinman, 2010) | own money at stake, lost on failure (self-chosen penalty) | 9 + 2 (7 before) | – | 4 + 0 | – | – | – |
| Illinois Workplace Wellness Study (Jones, Molitor and Reif, 2019) | reward for a healthy action | 6 + 20 (12 before) | 34 + 20 (27 before) | 10 + 0 (5 before) | 10 + 10 (10 before) | – | 6 + 10 (2 before) |
| Oregon Health Insurance Experiment | coverage given or withheld | 0 + 5 | 7 + 18 (10 before) | 2 + 15 (2 before) | 6 + 33 (4 before) | 10 + 25 (6 before) | – |
| Kenya malaria drug subsidy trial (Cohen, Dupas and Schaner, 2015) | price at the point of care | – | 0 + 1 (2 before) | 2 + 0 (2 before) | 11 + 10 (8 before) | 4 + 4 | – |
| RAND Health Insurance Experiment, teaching extract | price at the point of care | – | 0 + 0 (7 of unknown timing) | 7 + 0 | 4 + 0 | – | – |
| NHANES 2017-2018 with linked death records | no lever (survey) | 2 + 0 | 18 + 0 | – | – | – | – |

No dataset on disk has a penalty that someone else imposes on an unhealthy habit (a surcharge, or exclusion by habit). The deposit contracts are penalties people choose for themselves. Price and coverage levers are not tied to any habit.

## 4. Group sizes, and what they can show

"Stands out" is twice the largest standard error the two group sizes allow (both shares at 50%), in percentage points. As a rule of thumb, a difference below it cannot be told apart from chance with these group sizes; real shares far from 50% make it smaller. It treats people as independent, which is slightly optimistic where households or families were assigned together (Oregon, Kenya, RAND). Missing outcomes make it larger.

| Study | Comparison | Training group sizes | Stands out in training (points) | Test group sizes | Stands out in test (points) |
|---|---|---|---|---|---|
| Uganda | incentive against control | 138 and 144 | 11.9 | 34 and 36 | 23.9 |
| Uganda | deposit against control | 138 and 144 | 11.9 | 34 and 36 | 23.9 |
| Uganda | incentive against deposit | 138 and 138 | 12.0 | 34 and 34 | 24.3 |
| In It To Quit | rewards only against usual care | 86 and 82 | 15.4 | 21 and 21 | 30.9 |
| In It To Quit | all three incentive groups against usual care | 167 and 82 | 13.5 | 41 and 21 | 26.8 |
| In It To Quit | two commitment groups against rewards only | 81 and 86 | 15.5 | 20 and 21 | 31.2 |
| CARES, 6 months | offered CARES against control | 872 and 634 | 5.2 | 218 and 158 | 10.4 |
| CARES, 6 months | cue cards against control | 617 and 634 | 5.7 | 154 and 158 | 11.3 |
| Illinois, claims file | eligible against control | 2,638 and 1,229 | 3.5 | 662 and 305 | 6.9 |
| Illinois, biometrics file | eligible against control | 2,646 and 1,221 | 3.5 | 654 and 313 | 6.9 |
| Oregon, all persons | drawn against not drawn | 23,867 and 36,070 | 0.8 | 5,967 and 9,018 | 1.7 |
| Oregon, in-person responders | drawn against not drawn | 5,049 and 4,683 | 2.0 | not computed | not computed |
| Kenya | price 40 against price 500 | 577 and 144 | 9.3 | 145 and 36 | 18.6 |
| Kenya | price 40 against price 100 | 577 and 754 | 5.5 | 145 and 188 | 11.1 |
| Kenya | any test voucher against none, prices 40 to 100 | 1,300 and 787 | 4.5 | not computed | not computed |
| RAND, persons | free care against 95 percent | 2,555 and 679 | 4.3 | not computed | not computed |
| RAND, persons | free care against 25 percent | 2,555 and 919 | 3.8 | not computed | not computed |

- Illinois test sizes are the whole-file sizes in the manifest (3,300 and 1,534) minus the training sizes.
- Oregon in-person responders, the Kenya voucher comparison and RAND are given for training only: their test-set sizes cannot be counted from the tags.
- For a subgroup that is a share f of both groups, multiply by 1/sqrt(f). Example: a subgroup of 43% gives 1.52 times the number.
- **Illinois:** the training rows of the six files hold different numbers of eligible people (table below). The same row numbers were taken from every file, so the files do not all list people in the same order. The test rows of one file are therefore other people than the test rows of another file. Each file has a valid test set of its own; no analysis can join two files in any case.

### Group sizes in the training copies

| Groups | Sizes | Total |
|---|---|---|
| Uganda, `studygroup` (1 control, 2 incentive, 3 deposit) | 1: 144; 2: 138; 3: 138 | 420 |
| In It To Quit, `treatment` (0 usual care, 1 rewards only, 2 commitment, 3 pre-commitment) | 0: 82; 1: 86; 2: 34; 3: 47 | 249 |
| CARES 6 months, `group3` (0 control, 1 offered CARES, 2 cue cards) | 0: 634; 1: 872; 2: 617 | 2,123 |
| CARES 6 months, new survey forms only | 0: 508; 1: 457; 2: 511 | 1,476 |
| CARES 1 year, `group3` | 0: 498; 1: 617; 2: 484 | 1,599 |
| Illinois, `treat` in `participation.csv` | 0: 1,232; 1: 2,635 | 3,867 |
| Illinois, `treat` in `biometrics.csv` | 0: 1,221; 1: 2,646 | 3,867 |
| Illinois, `treat` in `claims.csv` | 0: 1,229; 1: 2,638 | 3,867 |
| Illinois, `treat` in `firm_admin.csv` | 0: 1,224; 1: 2,643 | 3,867 |
| Illinois, `treat` in `marathon.csv` | 0: 1,224; 1: 2,643 | 3,867 |
| Illinois, `treat` in `online_surveys.csv` | 0: 1,211; 1: 2,656 | 3,867 |
| Oregon, all persons: `treatment`, `numhh_list` | 0 / 1: 30,159; 0 / 2: 5,896; 0 / 3: 15; 1 / 1: 15,863; 1 / 2: 7,894; 1 / 3: 110 | 59,937 |
| Oregon, in-person responders: `treatment`, `numhh_list` | 0 / 1: 3,770; 0 / 2: 911; 0 / 3: 2; 1 / 1: 3,606; 1 / 2: 1,430; 1 / 3: 13 | 9,732 |
| Kenya households: `coartemprice`, `rdt_any` | 100 / 0: 264; 100 / 1: 490; 40 / 0: 262; 40 / 1: 315; 500 / 0: 144; 60 / 0: 261; 60 / 1: 495 | 2,231 |
| RAND person-years, `coins` | 0: 8,618; 100: 883; 25: 3,237; 50: 1,150; 95: 2,203 | 16,091 |
| RAND persons, `coins` | 0: 2,555; 100: 231; 25: 919; 50: 316; 95: 679 | 4,700 |
| NHANES, `eligstat` (1 = eligible for death follow-up) | 1: 4,647; 2: 2,718; 3: 38 | 7,403 |

### Units in the locked test sets, by split stratum (from the tags)

| Units | Test units per stratum |
|---|---|
| Uganda participants | studygroup=1: 36; studygroup=2: 34; studygroup=3: 34 |
| In It To Quit rows | treatment=0: 21; treatment=1: 21; treatment=2: 8; treatment=3: 12 |
| CARES persons (all files) | deposit account not in the survey files: 23; group3=0: 158; group3=1: 218; group3=2: 154 |
| Illinois rows | all rows: 967 |
| Oregon households | treatment=0\|numhh_list=1: 7,540; treatment=0\|numhh_list=2: 754; treatment=0\|numhh_list=3: 1; treatment=1\|numhh_list=1: 3,966; treatment=1\|numhh_list=2: 1,007; treatment=1\|numhh_list=3: 10 |
| Kenya households (all files) | household not in the main file: 51; price=100\|rdt_any=0: 66; price=100\|rdt_any=1: 122; price=40\|rdt_any=0: 66; price=40\|rdt_any=1: 79; price=500\|rdt_any=0: 36; price=60\|rdt_any=0: 65; price=60\|rdt_any=1: 124; purchases outside the project: 280 |
| RAND family-like groups | plan=1: 7; plan=10: 17; plan=11: 119; plan=13: 77; plan=14: 17; plan=15: 16; plan=16: 21; plan=17: 12; plan=18: 13; plan=19: 9; plan=2: 6; plan=3: 6; plan=4: 7; plan=5: 15; plan=6: 15; plan=7: 14; plan=8: 5; plan=9: 3 |
| NHANES persons | eligstat=1: 1,162; eligstat=2: 680; eligstat=3: 9 |
| Oregon persons (descriptive file rows) | treatment=0\|numhh_list=1: 7,540; treatment=0\|numhh_list=2: 1,475; treatment=0\|numhh_list=3: 3; treatment=1\|numhh_list=1: 3,966; treatment=1\|numhh_list=2: 1,971; treatment=1\|numhh_list=3: 30 |
| CARES rows of the 6-month file | group3=0: 158; group3=1: 218; group3=2: 154 |
| Kenya rows of the main household file | price=100\|rdt_any=0: 66; price=100\|rdt_any=1: 122; price=40\|rdt_any=0: 66; price=40\|rdt_any=1: 79; price=500\|rdt_any=0: 36; price=60\|rdt_any=0: 65; price=60\|rdt_any=1: 124 |

## 5. Check on the RAND extract: were the health measures taken before or after?

Of 4,700 persons in the training copy, 4,483 have more than one study year. The table gives the number of persons whose value differs between their years.

| Column | Persons whose value changes |
|---|---|
| `ghindx` | 0 |
| `mhi` | 0 |
| `disea` | 0 |
| `physlm` | 0 |
| `hlthg` | 0 |
| `hlthf` | 0 |
| `hlthp` | 0 |
| `xage` | 4,483 |
| `income` | 0 |
| `meddol` | 4,182 |
| `mdvis` | 3,915 |

The health columns `ghindx`, `mhi`, `disea`, `physlm`, `hlthg`, `hlthf`, `hlthp` never change within a person, while age, spending and visits do. So this extract holds one value per person for each of them. The documentation does not say when that value was taken. Until that is known, these columns cannot be read as results of the insurance plan; if they were taken at enrolment, they are starting characteristics.

## 6. Measures by dataset

### Uganda HIV retesting trial (Chamie et al., 2021)

**Kind of lever:** reward for a healthy action; own money at stake, lost on failure (self-chosen penalty).

**Design:** Adults at increased risk of HIV were put by chance into three groups. Control: no payment for retesting. Incentive: US$7 for retesting at 3 months and US$7 at 6 months. Deposit: the option to deposit US$6 of one's own money at the start and at 3 months; a deposit was returned with interest on retesting and lost otherwise. Making a deposit was voluntary.

**Source of this description:** Abstract of Chamie et al. (2021), PMID 33945526, read on 2026-11-19 through the fetch tool, which returns a summary made by a small model. Group sizes and the retesting counts in the whole file equal the published ones (manifest).

**Can be calculated directly** (groups formed by chance):

- The chance of retesting in the incentive group minus the chance in the control group, and the same for the deposit group: the effect of offering each lever.
- Incentive group against deposit group: a reward against a self-chosen penalty, in one trial and one population.
- People who must be offered the lever for one more retester = 1 / difference in chances.
- Reward money per extra retester: the reward is US$7 per retest, from the design.

**Can only be inferred** (needs more assumptions):

- The effect of actually making a deposit: the offer was random, the choice to deposit was not.
- Any effect on HIV infection or on health: the file has the retesting action, not a health result.

`aim3trial_final.csv`: 420 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `studygroup` | design | design | 420 |  | 1 = control, 2 = incentive, 3 = deposit |
| taken up | `BLdeposit` | record | after | 138 | Made deposit at BL? |  |
| taken up | `Mo3deposit_total` | record | after | 138 | Did pt. make a deposit at Mo 3 (ALL deposit arm) |  |
| taken up | `acceptdeposit` | reported | after | 138 | Accepts deposit at BL? |  |
| taken up | `willingtodeposit` | reported | after | 282 |  |  |
| taken up | `Mo3deposit3mo` | reported | after | withheld | Made a deposit at 3 months? | Count withheld: asked in one study group, of people who came back, so the count is an outcome count for that group. |
| taken up | `Mo6deposit6mo` | reported | after | withheld | Willing to make a deposit at 6 months? | Count withheld: asked in one study group, of people who came back, so the count is an outcome count for that group. |
| cost | `deposittoday` | record | after | withheld |  | no label in the file; the names suggest the amount deposited and the amount refunded on the day. Count withheld: filled only for people who made a deposit, which only the deposit group could do. |
| cost | `refundtoday` | record | after | withheld |  | no label in the file; the names suggest the amount deposited and the amount refunded on the day. Count withheld: filled only for people who made a deposit, which only the deposit group could do. |
| habit | `Mo3retest` | record | after | 420 | Retested at Mo 3? | the rewarded action; also use of a preventive service (access) |
| habit | `Mo6retest` | record | after | 420 | Retested at Mo 6? | the rewarded action; also use of a preventive service (access) |
| habit | `Mo3Mo6retest` | record | after | 420 | Retested at BOTH 3mo&6mo? | the rewarded action; also use of a preventive service (access) |
| habit | `Mo3hivtestagain` | reported | after | withheld | would you have retested today if not in the study? | the person's own view of what they would have done without the lever; useful only for inferring. Count withheld: filled only for people who came back at that visit, so the count is the number who retested. |
| habit | `Mo3noincentive` | reported | after | withheld | would you have retested today if no incentive? | the person's own view of what they would have done without the lever; useful only for inferring. Count withheld: asked in one study group, of people who came back, so the count is an outcome count for that group. |
| habit | `Mo3withinterest` | reported | after | withheld | Did the deposit & interest motivate you? | the person's own view of what they would have done without the lever; useful only for inferring. Count withheld: asked in one study group, of people who came back, so the count is an outcome count for that group. |
| habit | `Mo3notdeposited` | reported | after | withheld | Would you have tested today if you hadn't deposited? | the person's own view of what they would have done without the lever; useful only for inferring. Count withheld: asked in one study group, of people who came back, so the count is an outcome count for that group. |
| habit | `Mo6hivtestagain` | reported | after | withheld | would you have retested today if not in the study? | the person's own view of what they would have done without the lever; useful only for inferring. Count withheld: filled only for people who came back at that visit, so the count is the number who retested. |
| habit | `Mo6noincentive` | reported | after | withheld | would you have retested today if no incentive? | the person's own view of what they would have done without the lever; useful only for inferring. Count withheld: asked in one study group, of people who came back, so the count is an outcome count for that group. |
| habit | `Mo6withinterest` | reported | after | withheld | Did the deposit & interest motivate you? | the person's own view of what they would have done without the lever; useful only for inferring. Count withheld: asked in one study group, of people who came back, so the count is an outcome count for that group. |
| habit | `Mo6notdeposited` | reported | after | withheld | Would you have tested today if you hadn't deposited? | the person's own view of what they would have done without the lever; useful only for inferring. Count withheld: asked in one study group, of people who came back, so the count is an outcome count for that group. |
| cost | `travelcost` | reported | before | 420 |  | no label in the file; the names suggest travel cost and money made in one week |
| cost | `moneymade1week` | reported | before | 420 |  | no label in the file; the names suggest travel cost and money made in one week |
| access | `costoftravel` | reported | before | 6 |  | no label in the file; listed among concerns about HIV testing |
| access | `missingwork` | reported | before | 6 |  | no label in the file; listed among concerns about HIV testing |
| habit | `smoke` | reported | before | 420 |  | starting habits; most have no label in the file |
| habit | `currentlysmoke` | reported | before | 26 |  | starting habits; most have no label in the file |
| habit | `nuwcigarettes` | reported | before | 19 |  | starting habits; most have no label in the file |
| habit | `consumealcohol` | reported | before | 420 |  | starting habits; most have no label in the file |
| habit | `numdrinks` | reported | before | 276 |  | starting habits; most have no label in the file |
| habit | `numhivtests` | reported | before | 420 | # HIV tests in last 12mo | starting habits; most have no label in the file |
| habit | `hivtest_12month` | reported | before | 420 |  | starting habits; most have no label in the file |

### In It To Quit, U.S. Medicaid smokers (Anderson et al., 2021)

**Kind of lever:** reward for a healthy action; own money at stake, lost on failure (self-chosen penalty).

**Design:** Smokers were put by chance into usual care or one of three groups. All three groups received financial incentives for two months. 'Rewards Only' had nothing more. 'Commitment' had the option to start a deposit contract with the incentive earnings after the incentives ended. 'Pre-commitment' had the option to commit earned incentives in advance to such a contract. So no group risked money it had before the study.

**Source of this description:** Abstract of Anderson et al. (2021), PMID 34306224, read on 2026-11-19 through the fetch tool's summary. What the incentives were paid for, and the amounts, were not read. The abstract also reports a 12-month outcome; the file on disk holds 2 and 6 months only.

**Can be calculated directly** (groups formed by chance):

- The chance of passing the urine test at 2 and at 6 months in each incentive group minus the chance under usual care.
- The two commitment groups against Rewards Only: what the deposit option adds on top of a reward.
- Counselling sessions attended and prescriptions given, by group: use of quitting support (access).

**Can only be inferred** (needs more assumptions):

- The effect of a penalty on its own: every group other than usual care also received rewards.
- Cost per extra quitter: the incentive amounts are not in the file.

`I2Q_Tables_Data.csv`: 249 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `treatment` | design | design | 249 | Treatment Assignment |  |
| lever | `any_treat` | design | design | 249 | Any Treatment |  |
| habit | `urine_2m_pass` | test | after | 249 | Passed Urine Test at 2m |  |
| habit | `urine_6m_pass` | test | after | 249 | Passed Urine Test at 6m |  |
| access | `d_total_counsel` | record | after | 249 | Total Support Counselling Sessions Attended |  |
| access | `d_total_RX` | record | after | 249 | Total Support Perscriptions Given |  |
| habit | `b_smk_quit_times` | reported | before | 234 | Quit attempts in last year |  |
| habit | `b_cig20perday` | reported | before | 242 | Smoking more than 20 cigarettes a day |  |
| habit | `quit_more_year` | reported | before | 248 | Has quit 1 year or more since started smoking |  |
| habit | `b_fager_test_low` | reported | before | 249 | Low dependence |  |
| habit | `b_fager_test_lowmod` | reported | before | 249 | Low to moderate dependence |  |
| habit | `b_fager_test_mod` | reported | before | 249 | Moderate dependence |  |
| habit | `b_fager_test_high` | reported | before | 249 | High dependence |  |

### CARES commitment contract, Philippines (Giné, Karlan and Zinman, 2010)

**Kind of lever:** own money at stake, lost on failure (self-chosen penalty).

**Design:** Smokers were put by chance into three groups: offered the CARES contract, given cue cards, or neither. CARES is a voluntary savings account: the smoker deposits money for six months, then takes a urine test for nicotine and cotinine; on a pass the money is returned, on a fail it goes to charity.

**Source of this description:** Abstract on the journal page (American Economic Journal: Applied Economics 2(4)), read on 2026-11-19 through the fetch tool's summary. Group coding of `group3` was confirmed earlier from the data and the replication script (manifest).

**Can be calculated directly** (groups formed by chance):

- The chance of passing the urine test at 6 and at 12 months among those offered CARES minus the chance in the control group: the effect of offering a self-chosen penalty.
- The same for cue cards.
- The share who sign the contract when it is offered.

**Can only be inferred** (needs more assumptions):

- The effect on those who signed = effect of the offer / share who signed. This needs the assumption that the offer changes nothing for people who decline.
- People not found at follow-up have no test result. Counting them as still smoking, or leaving them out, are two different assumptions with two different answers.

`cares1yr_preanalysis.csv`: 1,599 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `group3` | design | design | 1,599 | treatment assignments for 3-group analysis (dc/no-dc together) |  |
| taken up | `takeup` | record | after | 1,599 | Did this respondent take up CARES? |  |
| habit | `passedtest_1yr` | test | after | 934 | Passed test?                 Y = yes,         N = no | stored as text Y or N |
| habit | `tooktest_1yr` | test | after | 976 | Took test?      Y = yes,         N = no | stored as text Y or N |
| habit | `found_1yr` | record | after | 1,597 | Found?  Y=yes; N= no | stored as text Y or N |

`cares6m.combined4_preanalysis.csv`: 2,123 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `group3` | design | design | 2,123 | treatment assignments for 3-group analysis (dc/no-dc together) | group3: 0 = control, 1 = offered CARES, 2 = cue cards (the label set in the file is shifted by one; see the manifest) |
| lever | `finalgroup` | design | design | 2,123 | treatment assignments for 4-group analysis (dc/no-dc separate) | group3: 0 = control, 1 = offered CARES, 2 = cue cards (the label set in the file is shifted by one; see the manifest) |
| lever | `treatment_dc` | design | design | 647 | 1 if final CARES offer included deposit collection. | group3: 0 = control, 1 = offered CARES, 2 = cue cards (the label set in the file is shifted by one; see the manifest) |
| lever | `treatment_nodc` | design | design | 647 | 1 if final CARES offer did not include collection. | group3: 0 = control, 1 = offered CARES, 2 = cue cards (the label set in the file is shifted by one; see the manifest) |
| taken up | `takeup` | record | after | 2,123 | Did this respondent take up CARES? |  |
| taken up | `takeup_cue` | record | after | 2,123 | accepted cue cards |  |
| taken up | `realclient_droppedout` | record | after | withheld | Did this CARES client drop out? | Count withheld: filled only for people who opened a CARES account, which only the group offered CARES could do. |
| cost | `balance` | record | after | withheld | CARES balance as of July 2007. | money the person put at stake. Count withheld: filled only for people who opened a CARES account, which only the group offered CARES could do. |
| cost | `balance_062607` | record | after | withheld | CARES account balance as of 6/26/2007. | money the person put at stake. Count withheld: filled only for people who opened a CARES account, which only the group offered CARES could do. |
| cost | `amountofsavings` | record | after | withheld | Amount of savings | money the person put at stake. Count withheld: filled only for people who opened a CARES account, which only the group offered CARES could do. |
| cost | `initianldeposit` | record | after | withheld |  | money the person put at stake. Count withheld: filled only for people who opened a CARES account, which only the group offered CARES could do. |
| habit | `passedtest` | test | after | 1,237 | indicator for the respondents passing urine test |  |
| habit | `tooktest` | test | after | 1,299 | indicator for the respondents taking urine test |  |
| habit | `realclient_passedtest` | test | after | 647 | Did this CARES client pass his/her urine test? |  |
| habit | `cuescontr_passedtest` | test | after | 647 | Passed test for urine follow-up within 6-week window? |  |
| habit | `pre_passedtest_urine` | test | after | 647 | Passed urine test in pre-April follow-up with urine test? |  |
| habit | `found` | record | after | 2,123 | indicator for the respondents found for the follow-up test | whether the person was found for the follow-up test; a model must say how people not found are treated |
| habit | `pre_smokeseveryday_selfreport1` | reported | after | 647 | Claimed to smoke every day in the pre-April follow-up with self report? |  |
| habit | `pre_smokeseveryday_both` | reported | after | 647 | Claimed to smoke every day in pre-April follow-up with urine *and* self-report? |  |
| habit | `perday` | reported | before | 2,119 | Number of sticks smoked per day. | actuallyquit_6mos is the person's own forecast of quitting |
| habit | `everyday` | reported | before | 2,123 | Do you smoke everyday? (Drop those who do not.) | actuallyquit_6mos is the person's own forecast of quitting |
| habit | `tried_quit` | reported | before | 2,122 | In the past 12 months, have you tried to stop smoking? | actuallyquit_6mos is the person's own forecast of quitting |
| habit | `want_quit` | reported | before | 2,122 | Do you want to quit smoking sometime in your life? | actuallyquit_6mos is the person's own forecast of quitting |
| habit | `so_addicted` | reported | before | 2,122 | Are you so addicted that you will need some sort of help to quit smoking? | actuallyquit_6mos is the person's own forecast of quitting |
| habit | `actuallyquit_6mos` | reported | before | 1,238 | Will you actually quit smoking in the next 6 months? | actuallyquit_6mos is the person's own forecast of quitting |
| habit | `smellsmoke` | record | before | 2,123 | Does this respondent smell like smoke? | interviewer's observation |

### Illinois Workplace Wellness Study (Jones, Molitor and Reif, 2019)

**Kind of lever:** reward for a healthy action.

**Design:** University employees were put by chance into a group eligible for a two-year workplace wellness programme with financial incentives (`treat` = 1) or a control group. The programme parts named in the files are a biometric screening, an online health risk assessment (HRA) and wellness activities. The reward is for taking part, not for a health result. The six public files cannot be linked to each other, so each file is analysed on its own.

**Source of this description:** Abstract of Jones, Molitor and Reif (2019), PMID 31564754, read on 2026-11-19 through the fetch tool's summary (it says eligibility and financial incentives were assigned at random at the individual level), and the repository's two README files, read in full. The incentive amounts are not in the public files.

**Can be calculated directly** (groups formed by chance):

- Average monthly medical spending, eligible group minus control, after one year and after 30 months (cost).
- Measured blood pressure, cholesterol, glucose and body mass index one and two years later, eligible minus control (health).
- Taking a screening in later years, gym visits and marathon entries from records, reported smoking and drinking (habits).
- Primary-care visits, emergency and hospital days from claims, and having a primary physician (access).

**Can only be inferred** (needs more assumptions):

- The effect of taking part, not just of being eligible = effect of eligibility / share who took part, with the same kind of assumption as for CARES.
- Which reward size works: the amounts were assigned by chance in the study but are not in the public files.
- Anything that joins two files, for example the spending of people with high blood pressure: the files cannot be linked.

`biometrics.csv`: 3,867 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `treat` | design | design | 3,867 | 0=control, 1=treat |  |
| lever | `Strata_biometrics` | design | design | 3,867 | Strata ID used for random treatment assignment |  |
| health | `bmi_2017` | test | after | 1,608 | Body Mass Index = weight / ((height/100)^2) (2017) |  |
| health | `bmi_2018` | test | after | 1,406 | Body Mass Index = weight / ((height/100)^2) (2018) |  |
| health | `bmi_2016` | test | before | 1,530 | Body Mass Index = weight / ((height/100)^2) (2016) |  |
| health | `systolic_2017` | test | after | 1,608 | Systolic blood pressure (mm Hg) (2017) |  |
| health | `systolic_2018` | test | after | 1,405 | Systolic blood pressure (mm Hg) (2018) |  |
| health | `systolic_2016` | test | before | 1,530 | Systolic blood pressure (mm Hg) (2016) |  |
| health | `diastolic_2017` | test | after | 1,608 | Diastolic blood pressure (mm Hg) (2017) |  |
| health | `diastolic_2018` | test | after | 1,405 | Diastolic blood pressure (mm Hg) (2018) |  |
| health | `diastolic_2016` | test | before | 1,530 | Diastolic blood pressure (mm Hg) (2016) |  |
| health | `glucose_2017` | test | after | 1,604 | Glucose (mg/dL) (2017) |  |
| health | `glucose_2018` | test | after | 1,406 | Glucose (mg/dL) (2018) |  |
| health | `glucose_2016` | test | before | 1,530 | Glucose (mg/dL) (2016) |  |
| health | `tc_2017` | test | after | 1,601 | Total cholesterol (mg/dL) (2017) |  |
| health | `tc_2018` | test | after | 1,394 | Total cholesterol (mg/dL) (2018) |  |
| health | `tc_2016` | test | before | 1,493 | Total cholesterol (mg/dL) (2016) |  |
| health | `hdl_2017` | test | after | 1,598 | HDL cholesterol (mg/dL) (2017) |  |
| health | `hdl_2018` | test | after | 1,400 | HDL cholesterol (mg/dL) (2018) |  |
| health | `hdl_2016` | test | before | 1,511 | HDL cholesterol (mg/dL) (2016) |  |
| health | `ldl_2017` | test | after | 1,548 | LDL cholesterol = TC - HDL - TRG/5 (2017) |  |
| health | `ldl_2018` | test | after | 1,336 | LDL cholesterol = TC - HDL - TRG/5 (2018) |  |
| health | `ldl_2016` | test | before | 1,307 | LDL cholesterol = TC - HDL - TRG/5 (2016) |  |
| health | `trg_2017` | test | after | 1,564 | Triglycerides (mg/dL) (2017) |  |
| health | `trg_2018` | test | after | 1,350 | Triglycerides (mg/dL) (2018) |  |
| health | `trg_2016` | test | before | 1,345 | Triglycerides (mg/dL) (2016) |  |
| health | `waist_2017` | test | after | 1,607 | Waist circumference (cm) (2017) |  |
| health | `waist_2018` | test | after | 1,401 | Waist circumference (cm) (2018) |  |
| health | `waist_2016` | test | before | 1,529 | Waist circumference (cm) (2016) |  |
| health | `weight_2017` | test | after | 1,608 | Weight (kg) (2017) |  |
| health | `weight_2018` | test | after | 1,406 | Weight (kg) (2018) |  |
| health | `weight_2016` | test | before | 1,530 | Weight (kg) (2016) |  |
| health | `high_bmi_2017` | test | after | 1,608 | BMI >= 30 (2017) |  |
| health | `high_bmi_2018` | test | after | 1,406 | BMI >= 30 (2018) |  |
| health | `high_bmi_2016` | test | before | 1,530 | BMI >= 30 (2016) |  |
| health | `high_bp_2017` | test | after | 1,608 | Blood pressure >= 130/80 (2017) |  |
| health | `high_bp_2018` | test | after | 1,405 | Blood pressure >= 130/80 (2018) |  |
| health | `high_bp_2016` | test | before | 1,530 | Blood pressure >= 130/80 (2016) |  |
| health | `high_chol_2017` | test | after | 1,548 | LDL >= 100 mg/dL (2017) |  |
| health | `high_chol_2018` | test | after | 1,336 | LDL >= 100 mg/dL (2018) |  |
| health | `high_chol_2016` | test | before | 1,307 | LDL >= 100 mg/dL (2016) |  |
| health | `high_gluc_2017` | test | after | 1,604 | Glucose >= 100 mg/dL (2017) |  |
| health | `high_gluc_2018` | test | after | 1,406 | Glucose >= 100 mg/dL (2018) |  |
| health | `high_gluc_2016` | test | before | 1,530 | Glucose >= 100 mg/dL (2016) |  |
| habit | `tobacco_none_2017` | reported | after | 1,593 | Does not use tobacco of any form/kind (excludes e-cigs) (2017) |  |
| habit | `tobacco_none_2018` | reported | after | 1,400 | Does not use tobacco of any form/kind (excludes e-cigs) (2018) |  |
| habit | `tobacco_none_2016` | reported | before | 1,523 | Does not use tobacco of any form/kind (excludes e-cigs) (2016) |  |
| habit | `activity_any_2017` | reported | after | 1,593 | Engage in physical activity 1 or more times per week (2017) |  |
| habit | `activity_any_2018` | reported | after | 1,399 | Engage in physical activity 1 or more times per week (2018) |  |
| habit | `activity_any_2016` | reported | before | 1,518 | Engage in physical activity 1 or more times per week (2016) |  |
| habit | `activity_more_2017` | reported | after | 1,593 | Engage in physical activity 3 or more times per week (2017) |  |
| habit | `activity_more_2018` | reported | after | 1,399 | Engage in physical activity 3 or more times per week (2018) |  |
| habit | `activity_more_2016` | reported | before | 1,518 | Engage in physical activity 3 or more times per week (2016) |  |
| health | `anxiety_never_2017` | reported | after | 1,593 | Feel tense, anxious, or depressed never/rarely (2017) |  |
| health | `anxiety_never_2018` | reported | after | 1,400 | Feel tense, anxious, or depressed never/rarely (2018) |  |
| health | `anxiety_never_2016` | reported | before | 1,522 | Feel tense, anxious, or depressed never/rarely (2016) |  |
| access | `has_pcp_2017` | reported | after | 1,591 | Has a primary physician (2017) |  |
| access | `has_pcp_2018` | reported | after | 1,400 | Has a primary physician (2018) |  |
| access | `has_pcp_2016` | reported | before | 1,517 | Has a primary physician (2016) |  |

`claims.csv`: 3,867 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `treat` | design | design | 3,867 | 0=control, 1=treat |  |
| lever | `Strata_claims` | design | design | 3,867 | Strata ID used for random treatment assignment |  |
| cost | `spend_0816_0717` | record | after | 2,579 | Avg monthly spending, 8/16 - 7/17 |  |
| cost | `spend_0816_0119` | record | after | 2,640 | Avg monthly spending, 8/16 - 1/19 |  |
| cost | `spendHosp_0816_0717` | record | after | 2,579 | Avg monthly spending (hospital care), 8/16 - 7/17 |  |
| cost | `spendHosp_0816_0119` | record | after | 2,640 | Avg monthly spending (hospital care), 8/16 - 1/19 |  |
| cost | `spendOff_0816_0717` | record | after | 2,579 | Avg monthly spending (office care), 8/16 - 7/17 |  |
| cost | `spendOff_0816_0119` | record | after | 2,640 | Avg monthly spending (office care), 8/16 - 1/19 |  |
| cost | `spendRx_0816_0717` | record | after | 2,579 | Avg monthly spending (Rx), 8/16 - 7/17 |  |
| cost | `spendRx_0816_0119` | record | after | 2,640 | Avg monthly spending (Rx), 8/16 - 1/19 |  |
| cost | `nonzero_spend_0816_0717` | record | after | 2,579 | Non-zero spending, 8/16 - 7/17 |  |
| cost | `nonzero_spend_0816_0119` | record | after | 2,640 | Non-zero spending, 8/16 - 1/19 |  |
| cost | `spend_0715_0716` | record | before | 2,567 | Avg monthly spending, 7/15 - 7/16 |  |
| cost | `spendHosp_0715_0716` | record | before | 2,567 | Avg monthly spending (hospital care), 7/15 - 7/16 |  |
| cost | `spendOff_0715_0716` | record | before | 2,567 | Avg monthly spending (office care), 7/15 - 7/16 |  |
| cost | `spendRx_0715_0716` | record | before | 2,567 | Avg monthly spending (Rx), 7/15 - 7/16 |  |
| cost | `nonzero_spend_0715_0716` | record | before | 2,567 | Non-zero spending, 7/15 - 7/16 |  |
| access | `pcp_any_visits_0816_0717` | record | after | 2,579 | Any claims with PCP, 8/16 - 7/17 |  |
| access | `pcp_any_visits_0816_0718` | record | after | 2,634 | Any claims with PCP, 8/16 - 7/18 |  |
| access | `pcp_total_visits_0816_0717` | record | after | 2,579 | Total claims with PCP, 8/16 - 7/17 |  |
| access | `pcp_total_visits_0816_0718` | record | after | 2,634 | Total claims with PCP, 8/16 - 7/18 |  |
| access | `pos_office_outpatient_0816_0717` | record | after | 2,579 | Office, outpatient, and preventive services (#days w/ >=1 claim), 8/16 - 7/17 |  |
| access | `pos_office_outpatient_0816_0718` | record | after | 2,634 | Office, outpatient, and preventive services (#days w/ >=1 claim), 8/16 - 7/18 |  |
| access | `pos_er_critical_0816_0717` | record | after | 2,579 | Emergency department and critical care services (#days w/ >=1 claim), 8/16 - 7/1 |  |
| access | `pos_er_critical_0816_0718` | record | after | 2,634 | Emergency department and critical care services (#days w/ >=1 claim), 8/16 - 7/1 |  |
| access | `pos_hospital_0816_0717` | record | after | 2,579 | Hospital inpatient and observation services (#days w/ >=1 claim), 8/16 - 7/17 |  |
| access | `pos_hospital_0816_0718` | record | after | 2,634 | Hospital inpatient and observation services (#days w/ >=1 claim), 8/16 - 7/18 |  |
| access | `pcp_any_visits_1015_0716` | record | before | 2,564 | Any claims with PCP, 10/15 - 7/16 |  |
| access | `pcp_total_visits_1015_0716` | record | before | 2,564 | Total claims with PCP, 10/15 - 7/16 |  |
| access | `pos_office_outpatient_1015_0716` | record | before | 2,564 | Office, outpatient, and preventive services (#days w/ >=1 claim), 10/15 - 7/16 |  |
| access | `pos_er_critical_1015_0716` | record | before | 2,564 | Emergency department and critical care services (#days w/ >=1 claim), 10/15 - 7/ |  |
| access | `pos_hospital_1015_0716` | record | before | 2,564 | Hospital inpatient and observation services (#days w/ >=1 claim), 10/15 - 7/16 |  |
| health | `diabetes_0816_0717` | record | after | 2,579 | Had diabetes diagnosis, 8/16 - 7/17 | a diagnosis written on an insurance claim |
| health | `diabetes_0816_0718` | record | after | 2,634 | Had diabetes diagnosis, 8/16 - 7/18 | a diagnosis written on an insurance claim |
| health | `hypertension_0816_0717` | record | after | 2,579 | Had hypertension diagnosis, 8/16 - 7/17 | a diagnosis written on an insurance claim |
| health | `hypertension_0816_0718` | record | after | 2,634 | Had hypertension diagnosis, 8/16 - 7/18 | a diagnosis written on an insurance claim |
| health | `hyperlipidemia_0816_0717` | record | after | 2,579 | Had hyperlipidemia diagnosis, 8/16 - 7/17 | a diagnosis written on an insurance claim |
| health | `hyperlipidemia_0816_0718` | record | after | 2,634 | Had hyperlipidemia diagnosis, 8/16 - 7/18 | a diagnosis written on an insurance claim |
| health | `diabetes_1015_0716` | record | before | 2,564 | Had diabetes diagnosis, 10/15 - 7/16 | a diagnosis written on an insurance claim |
| health | `hypertension_1015_0716` | record | before | 2,564 | Had hypertension diagnosis, 10/15 - 7/16 | a diagnosis written on an insurance claim |
| health | `hyperlipidemia_1015_0716` | record | before | 2,564 | Had hyperlipidemia diagnosis, 10/15 - 7/16 | a diagnosis written on an insurance claim |
| feature | `covg_0816_0717` | record | after | 3,867 | Fraction months w/ health coverage, 8/16 - 7/17 | share of months with health coverage; the documentation uses it as a weight for spending |
| feature | `covg_0816_0119` | record | after | 3,867 | Fraction months w/ health coverage, 8/16 - 1/19 | share of months with health coverage; the documentation uses it as a weight for spending |

`firm_admin.csv`: 3,867 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `treat` | design | design | 3,867 | 0=control, 1=treat |  |
| habit | `gym_0816_0717` | record | after | 3,867 | Campus rec visits (days/year), 8/16 - 7/17 |  |
| habit | `gym_0816_0119` | record | after | 3,867 | Campus rec visits (days/year), 8/16 - 1/19 |  |
| habit | `gym_0815_0716` | record | before | 3,867 | Campus rec visits (days/year), 8/15 - 7/16 |  |
| work | `sickleave_0816_0717` | record | after | 3,867 | Sick leave (days/year), 8/16 - 7/17 |  |
| work | `sickleave_0816_0119` | record | after | 3,867 | Sick leave (days/year), 8/16 - 1/19, assumes 0 for non-CS for 8/18-1/19. |  |
| work | `terminated_0717` | record | after | 3,867 | Not employed as of 8/15/17 = 1-employed_0717 |  |
| work | `terminated_0119` | record | after | 3,867 | Not employed as of 1/31/19 = 1-employed_0119 |  |
| work | `promotion_0616_0717` | record | after | 3,297 | Promotion between 6/16 and 7/17 |  |
| work | `promotion_0616_0119` | record | after | 2,894 | Promotion between 6/16 and 1/19 |  |
| work | `sickleave_0815_0716` | record | before | 3,867 | Sick leave (days/year), 8/15 - 7/16 |  |
| work | `prod_index_yr1` | mixed | after | 2,627 | Year 1 productivity index, based on 2017 svy and 07/17 admin vars |  |
| work | `prod_index_yr2` | mixed | after | 2,297 | Year 2 productivity index, based on 2018 svy and 01/19 admin vars |  |
| work | `prod_index_yr0` | mixed | before | 3,802 | Baseline productivity index, based on svy and admin vars |  |

`marathon.csv`: 3,867 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `treat` | design | design | 3,867 | 0=control, 1=treat |  |
| habit | `marathon_2017` | record | after | 3,867 | IL Marathon participant in 2017 |  |
| habit | `marathon_2018` | record | after | 3,867 | IL Marathon participant in 2018 |  |
| habit | `marathon_2014_2016` | record | before | 3,867 | IL Marathon participant anytime 2014-2016 |  |

`online_surveys.csv`: 3,867 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `treat` | design | design | 3,867 | 0=control, 1=treat |  |
| habit | `cursmk_0717` | reported | after | 2,847 | Current smoker (2017) |  |
| habit | `cursmk_0718` | reported | after | 2,409 | Current smoker (2018) |  |
| habit | `cursmk_0716` | reported | before | 3,866 | Current smoker (2016) |  |
| habit | `othersmk_0717` | reported | after | 2,847 | Other (non-cigarette) tobacco use (2017) |  |
| habit | `othersmk_0718` | reported | after | 2,410 | Other (non-cigarette) tobacco use (2018) |  |
| habit | `othersmk_0716` | reported | before | 3,866 | Other (non-cigarette) tobacco use (2016) |  |
| habit | `formsmk_0717` | reported | after | 2,847 | Former smoker (2017) |  |
| habit | `formsmk_0718` | reported | after | 2,409 | Former smoker (2018) |  |
| habit | `formsmk_0716` | reported | before | 3,866 | Former smoker (2016) |  |
| habit | `drink_0717` | reported | after | 2,845 | Drinker (2017) |  |
| habit | `drink_0718` | reported | after | 2,409 | Drinker (2018) |  |
| habit | `drink_0716` | reported | before | 3,863 | Drinker (2016) |  |
| habit | `drinkhvy_0717` | reported | after | 2,843 | Heavy drinker (2017) |  |
| habit | `drinkhvy_0718` | reported | after | 2,409 | Heavy drinker (2018) |  |
| habit | `drinkhvy_0716` | reported | before | 3,862 | Heavy drinker (2016) |  |
| habit | `active_0717` | reported | after | 2,847 | Physically active (2017) |  |
| habit | `active_0718` | reported | after | 2,412 | Physically active (2018) |  |
| habit | `active_0716` | reported | before | 3,867 | Physically active (2016) |  |
| habit | `active_try_0717` | reported | after | 2,847 | Trying to be more active (2017) |  |
| habit | `active_try_0718` | reported | after | 2,412 | Trying to be more active (2018) |  |
| habit | `active_try_0716` | reported | before | 3,867 | Trying to be more active (2016) |  |
| health | `health1_0717` | reported | after | 2,847 | Health is excellent or very good (2017) |  |
| health | `health1_0718` | reported | after | 2,412 | Health is excellent or very good (2018) |  |
| health | `health1_0716` | reported | before | 3,867 | Health is excellent or very good (2016) |  |
| health | `health2_0717` | reported | after | 2,847 | Health is not poor (2017) |  |
| health | `health2_0718` | reported | after | 2,412 | Health is not poor (2018) |  |
| health | `health2_0716` | reported | before | 3,867 | Health is not poor (2016) |  |
| health | `chronic_0717` | reported | after | 2,846 | Has at least 1 chronic condition (2017) |  |
| health | `chronic_0718` | reported | after | 2,412 | Has at least 1 chronic condition (2018) |  |
| health | `chronic_0716` | reported | before | 3,867 | Has at least 1 chronic condition (2016) |  |
| health | `problems_0717` | reported | after | 2,847 | Problems with physical activities or pain (2017) |  |
| health | `problems_0718` | reported | after | 2,412 | Problems with physical activities or pain (2018) |  |
| health | `problems_0716` | reported | before | 3,867 | Problems with physical activities or pain (2016) |  |
| health | `energy_0717` | reported | after | 2,846 | Lots of energy (2017) |  |
| health | `energy_0718` | reported | after | 2,411 | Lots of energy (2018) |  |
| health | `energy_0716` | reported | before | 3,867 | Lots of energy (2016) |  |
| health | `ehealth_0717` | reported | after | 2,846 | Emotional health (2017) |  |
| health | `ehealth_0718` | reported | after | 2,410 | Emotional health (2018) |  |
| health | `ehealth_0716` | reported | before | 3,867 | Emotional health (2016) |  |
| health | `overweight_0717` | reported | after | 2,847 | Overweight status (2017) |  |
| health | `overweight_0718` | reported | after | 2,411 | Overweight status (2018) |  |
| health | `overweight_0716` | reported | before | 3,867 | Overweight status (2016) |  |
| health | `badhealth_0717` | reported | after | 2,847 | High blood pressure, cholesterol, or glucose (2017) |  |
| health | `badhealth_0718` | reported | after | 2,411 | High blood pressure, cholesterol, or glucose (2018) |  |
| health | `badhealth_0716` | reported | before | 3,867 | High blood pressure, cholesterol, or glucose (2016) |  |
| health | `sickdays_0717` | reported | after | 2,845 | Sick days in past 12 months (baseline survey) (2017) |  |
| health | `sickdays_0718` | reported | after | 2,410 | Sick days in past 12 months (baseline survey) (2018) |  |
| health | `sickdays_0716` | reported | before | 3,862 | Sick days in past 12 months (baseline survey) (2016) |  |
| access | `physician_0717` | reported | after | 2,847 | Physician or ER utilization (2017) |  |
| access | `physician_0718` | reported | after | 2,411 | Physician or ER utilization (2018) |  |
| access | `physician_0716` | reported | before | 3,866 | Physician or ER utilization (2016) |  |
| access | `hospital_0717` | reported | after | 2,847 | Hospital utilization (2017) |  |
| access | `hospital_0718` | reported | after | 2,411 | Hospital utilization (2018) |  |
| access | `hospital_0716` | reported | before | 3,866 | Hospital utilization (2016) |  |
| access | `druguse_0717` | reported | after | 2,847 | Taking 1+ prescription/OTC drugs (2017) |  |
| access | `druguse_0718` | reported | after | 2,412 | Taking 1+ prescription/OTC drugs (2018) |  |
| access | `druguse_0716` | reported | before | 3,863 | Taking 1+ prescription/OTC drugs (2016) |  |
| access | `everscreen_0717` | reported | after | 2,847 | Had at least 1 previous health screening (2017) |  |
| access | `everscreen_0718` | reported | after | 2,412 | Had at least 1 previous health screening (2018) |  |
| access | `everscreen_0716` | reported | before | 3,867 | Had at least 1 previous health screening (2016) |  |
| work | `productive_0717` | reported | after | 2,847 | Feel very productive at work (2017) |  |
| work | `productive_0718` | reported | after | 2,409 | Feel very productive at work (2018) |  |
| work | `presenteeism_0717` | reported | after | 2,847 | SPS-6 (Stanford Presenteeism Scale, range 6-30) (2017) |  |
| work | `presenteeism_0718` | reported | after | 2,412 | SPS-6 (Stanford Presenteeism Scale, range 6-30) (2018) |  |
| work | `jobsatisf1_0717` | reported | after | 2,845 | Very satisfied with job (2017) |  |
| work | `jobsatisf1_0718` | reported | after | 2,409 | Very satisfied with job (2018) |  |
| work | `happywork_0717` | reported | after | 2,842 | Happier at work than last year (2017) |  |
| work | `happywork_0718` | reported | after | 2,405 | Happier at work than last year (2018) |  |

`participation.csv`: 3,867 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `treat` | design | design | 3,867 | 0=control, 1=treat |  |
| taken up | `screening2016_c` | record | after | 2,635 | Completed biometric screening |  |
| taken up | `hra_c_yr1` | record | after | 2,635 | Completed 2016 Wellsource HRA |  |
| taken up | `hra_c_yr2` | record | after | 3,855 | Completed 2017 Wellsource HRA |  |
| taken up | `activity_f_c_yr1` | record | after | 2,635 | Completed Fall 2016 activity |  |
| taken up | `activity_s_c_yr1` | record | after | 2,635 | Completed Spring 2017 activity |  |
| taken up | `activity_f_c_yr2` | record | after | 2,635 | Completed Fall 2017 activity |  |
| taken up | `activity_s_c_yr2` | record | after | 2,635 | Completed Spring 2018 activity |  |
| habit | `screening2017_c` | record | after | 3,867 | Completed 2017 follow-up screening | taking a health screening one and two years later |
| habit | `screening2018_c` | record | after | 3,867 | Completed 2018 follow-up screening | taking a health screening one and two years later |
| feature | `male` | design | before | 3,867 | Male indicator (strata var) | the variables the random assignment was balanced on |
| feature | `age50` | design | before | 3,867 | Ages 50 and over (strata var) | the variables the random assignment was balanced on |
| feature | `age37_49` | design | before | 3,867 | Ages 37-49 (strata var) | the variables the random assignment was balanced on |
| feature | `white` | design | before | 3,867 | HR race is white (strata var) | the variables the random assignment was balanced on |
| feature | `salaryQ1` | design | before | 3,867 | Bottom quartile of study participant salary (strata var) | the variables the random assignment was balanced on |
| feature | `salaryQ2` | design | before | 3,867 | Second quartile of study participant salary (strata var) | the variables the random assignment was balanced on |
| feature | `salaryQ3` | design | before | 3,867 | Third quartile of study participant salary (strata var) | the variables the random assignment was balanced on |
| feature | `salaryQ4` | design | before | 3,867 | Top quartile of study participant salary (strata var) | the variables the random assignment was balanced on |
| feature | `CS` | design | before | 3,867 | Civil Service (strata var) | the variables the random assignment was balanced on |
| feature | `faculty` | design | before | 3,867 | Faculty (strata var) | the variables the random assignment was balanced on |
| feature | `AP` | design | before | 3,867 | Academic Professional (strata var) | the variables the random assignment was balanced on |

### Oregon Health Insurance Experiment

**Kind of lever:** coverage given or withheld.

**Design:** Low-income uninsured adults who signed up were drawn by lottery for the chance to apply for Medicaid. The draw did not depend on any habit. Selection was random only given the number of household members on the list. Being drawn is not the same as being covered: enrolment is in the state programs file.

**Source of this description:** Starting guide in the data folder, read earlier (manifest). The full user guide and the codebooks were not read.

**Can be calculated directly** (groups formed by chance):

- For every measure: people drawn minus people not drawn, compared within the same household size on the list. This is the effect of winning the chance to apply.
- Measured health, cost to the person, access and quality are all recorded for one population.

**Can only be inferred** (needs more assumptions):

- The effect of being covered = effect of winning / difference in the share covered between winners and the others. This needs the assumption that winning matters only through coverage.
- Whether the effect differs for smokers: smoking was asked after the lottery, so coverage may have changed who counts as a smoker.
- What excluding a group from coverage would do: the reverse of giving coverage, assumed to be symmetric.
- Cost to the payer: the files have hospital charges and the person's own spending, not what Medicaid paid.

`oregonhie_descriptive_vars.csv`: 59,937 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `treatment` | design | design | 59,937 | Selected in the lottery | numhh_list: the chance of being drawn depends on it, so every comparison must account for it |
| lever | `numhh_list` | design | design | 59,937 | Number of people in household on lottery list | numhh_list: the chance of being drawn depends on it, so every comparison must account for it |
| lever | `draw_lottery` | design | design | 59,937 | Lottery draw for those selected, 'matched' draw for those not (see User Guide) | numhh_list: the chance of being drawn depends on it, so every comparison must account for it |
| taken up | `applied_app` | record | after | 23,837 | Submitted an application to OHP |  |
| taken up | `approved_app` | record | after | 23,837 | Application approved |  |
| health | `postn_death` | record | after | 59,937 | Death post notification date (2008 and 2009): Oregon Vital Statistics data |  |
| feature | `birthyear_list` | record | before | 59,937 | Birth year: lottery list data | known from the lottery list, so the lottery cannot have changed them |
| feature | `female_list` | record | before | 59,937 | Female: lottery list data | known from the lottery list, so the lottery cannot have changed them |
| feature | `english_list` | record | before | 59,937 | Individual requested english-language materials: lottery list data | known from the lottery list, so the lottery cannot have changed them |
| feature | `self_list` | record | before | 59,937 | Individual signed him or herself up for the lottery list | known from the lottery list, so the lottery cannot have changed them |
| feature | `first_day_list` | record | before | 59,937 | Signed up for lottery list on first day: lottery list data | known from the lottery list, so the lottery cannot have changed them |
| feature | `have_phone_list` | record | before | 59,937 | Gave a phone number on lottery sign up: lottery list data | known from the lottery list, so the lottery cannot have changed them |
| feature | `pobox_list` | record | before | 59,937 | Gave a PO Box as an address: lottery list data | known from the lottery list, so the lottery cannot have changed them |
| feature | `zip_msa_list` | record | before | 59,936 | Zip code from lottery list is a metropolitan statistical area | known from the lottery list, so the lottery cannot have changed them |

`oregonhie_ed_vars.csv`: 19,675 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| access | `any_visit_ed` | record | after | 19,675 | Any ED visit in the study period |  |
| access | `num_visit_cens_ed` | record | after | 19,653 | Number of ED visits in the study period (Censored) |  |
| access | `any_hosp_ed` | record | after | 19,675 | Any ED visit resulting in a hospitalization in the study period |  |
| access | `num_hosp_cens_ed` | record | after | 19,673 | Number of ED visits resulting in a hospitalization in the study period (Censored |  |
| access | `any_out_ed` | record | after | 19,675 | Any Outpatient ED visit in the study period |  |
| access | `num_out_cens_ed` | record | after | 19,654 | Number of Outpatient ED visits in the study period (Censored) |  |
| access | `any_visit_pre_ed` | record | before | 19,675 | Any ED visit, pre-randomization |  |
| access | `num_visit_pre_cens_ed` | record | before | 19,664 | Number of of ED visits, pre-randomization (Censored) |  |
| access | `any_hosp_pre_ed` | record | before | 19,675 | Any ED visit resulting in a hospitalization, pre-randomization |  |
| access | `num_hosp_pre_cens_ed` | record | before | 19,673 | Number of ED visits resulting in a hospitalization, pre-randomization (Censored) |  |
| quality | `num_ne_ed` | record | after | 19,663 | Number of non-emergent ED visits in the study period (see codebook) | emergency visits sorted by whether earlier or ordinary care could have dealt with them |
| quality | `num_epct_ed` | record | after | 19,657 | Number of primary care treatable ED visits in the study period (see codebook) | emergency visits sorted by whether earlier or ordinary care could have dealt with them |
| quality | `num_edcnpa_ed` | record | after | 19,672 | Number of emergent, preventable ED visits in the study period (see codebook) | emergency visits sorted by whether earlier or ordinary care could have dealt with them |
| quality | `num_edcnnp_ed` | record | after | 19,666 | Number of emergent, non-preventable ED visits in the study period (see codebook) | emergency visits sorted by whether earlier or ordinary care could have dealt with them |
| quality | `any_acsc_ed` | record | after | 19,675 | Any ambulatory case sensitive ED visit in the study period | emergency visits sorted by whether earlier or ordinary care could have dealt with them |
| quality | `any_chron_ed` | record | after | 19,675 | Any ED visit for chronic condition, study period | emergency visits sorted by whether earlier or ordinary care could have dealt with them |
| quality | `num_ne_pre_ed` | record | before | 19,668 | Number of non-emergent ED visits, pre-randomization(see codebook) |  |
| quality | `num_epct_pre_ed` | record | before | 19,665 | Number of primary care treatable ED visits, pre-randomization (see codebook) |  |
| quality | `num_edcnpa_pre_ed` | record | before | 19,672 | Number of emergent, preventable ED visits, pre-randomization (see codebook) |  |
| quality | `num_edcnnp_pre_ed` | record | before | 19,667 | Number of emergent, non-preventable ED visits, pre-randomization (see codebook) |  |
| quality | `any_acsc_pre_ed` | record | before | 19,675 | Any ambulatory case sensitive ED visit, pre-randomization |  |
| quality | `any_chron_pre_ed` | record | before | 19,675 | Any ED visit for chronic condition, pre-randomization |  |
| cost | `charg_tot_ed` | record | after | 19,663 | Sum of total charges in the study period | charges billed by hospitals, not what was paid |
| cost | `ed_charg_tot_ed` | record | after | 19,659 | Sum of total ED charges in the study period | charges billed by hospitals, not what was paid |
| cost | `charg_tot_pre_ed` | record | before | 19,668 | Sum of total charges, pre-randomization | charges billed by hospitals, not what was paid |
| cost | `ed_charg_tot_pre_ed` | record | before | 19,661 | Sum of total ED charges, pre-randomization | charges billed by hospitals, not what was paid |
| feature | `sample_ed` | design | design | 19,675 | Individual residing in a zip code included in the ED study | only people in the postal areas of the emergency-department study |

`oregonhie_inperson_vars.csv`: 16,466 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| taken up | `ins_any_inp` | reported | after | 9,716 | Has any medical insurance at time of interview |  |
| taken up | `ins_ohp_inp` | reported | after | 9,716 | Has OHP insurance |  |
| taken up | `ins_private_inp` | reported | after | 9,716 | Has private insurance (either employer provided or privately purchased) |  |
| health | `bp_sar_inp` | test | after | 9,702 | Systolic blood pressure, average of three consecutive readings |  |
| health | `bp_dar_inp` | test | after | 9,702 | Diastolic blood pressure, average of three consecutive readings |  |
| health | `chl_inp` | test | after | 9,683 | Total cholesterol (dried blood spot test) |  |
| health | `hdl_inp` | test | after | 9,681 | HDL cholesterol (dried blood spot test) |  |
| health | `a1c_inp` | test | after | 9,659 | Hemoglobin A1C (dried blood spot test) |  |
| health | `bmi_inp` | test | after | 9,684 | Body Mass Index |  |
| health | `cvd_risk_point_inp` | mixed | after | 7,494 | Cardiovascular Risk, Framingham risk score | Framingham score, calculated from measured and reported values |
| health | `health_last12_inp` | reported | after | 9,728 | General health in last 12 months |  |
| health | `health_change_inp` | reported | after | 9,729 | Health status compared to 12 months ago |  |
| health | `sf4_inp` | reported | after | 9,729 | Level of bodily pain, last 4 weeks |  |
| health | `phqtot_inp` | reported | after | 9,677 | PHQ total severity score |  |
| health | `pcs8_score_inp` | reported | after | 9,710 | SF-8 physical component score |  |
| health | `mcs8_score_inp` | reported | after | 9,710 | SF-8 mental component score |  |
| health | `happiness_inp` | reported | after | 9,715 | Happiness |  |
| health | `ast_dx_pre_lottery_inp` | reported | before | 9,732 | Diagnosed with asthma before the lottery (March 10th, 2008) | asked at the visit about the time before the lottery |
| health | `dia_dx_pre_lottery_inp` | reported | before | 9,732 | Diagnosed with diabetes before the lottery (March 10th, 2008) | asked at the visit about the time before the lottery |
| health | `hbp_dx_pre_lottery_inp` | reported | before | 9,732 | Diagnosed with hypertension before the lottery (March 10th, 2008) | asked at the visit about the time before the lottery |
| health | `chl_dx_pre_lottery_inp` | reported | before | 9,732 | Diagnosed with high cholesterol before the lottery (March 10th, 2008) | asked at the visit about the time before the lottery |
| health | `ami_dx_pre_lottery_inp` | reported | before | 9,732 | Diagnosed with heart attack before the lottery (March 10th, 2008) | asked at the visit about the time before the lottery |
| health | `chf_dx_pre_lottery_inp` | reported | before | 9,732 | Diagnosed with congestive heart failure before the lottery (March 10th, 2008) | asked at the visit about the time before the lottery |
| health | `emp_dx_pre_lottery_inp` | reported | before | 9,732 | Diagnosed with emphysema/COPD before the lottery (March 10th, 2008) | asked at the visit about the time before the lottery |
| health | `kid_dx_pre_lottery_inp` | reported | before | 9,732 | Diagnosed with kidney failure before the lottery (March 10th, 2008) | asked at the visit about the time before the lottery |
| health | `cancer_dx_pre_lottery_inp` | reported | before | 9,732 | Diagnosed with cancer before the lottery (March 10th, 2008) | asked at the visit about the time before the lottery |
| health | `dep_dx_pre_lottery_inp` | reported | before | 9,732 | Diagnosed with depression before the lottery (March 10th, 2008) | asked at the visit about the time before the lottery |
| habit | `smk_curr_inp` | reported | after | 9,731 | Current smoking | asked after the lottery, so coverage may have changed it |
| cost | `tot_med_spend_other_inp` | reported | after | 9,698 | Total medical spending |  |
| cost | `any_oop_spending_inp` | reported | after | 9,705 | Any out of pocket medical spending |  |
| cost | `owe_inp` | reported | after | 9,640 | Currently owe money for health care expenses |  |
| cost | `borrow_inp` | reported | after | 9,723 | Last 12 months, borrowed money/skipped other bills to pay health care bills |  |
| cost | `catastrophic_exp_inp` | mixed | after | 9,391 | Catastrophic exp: tot spending > 30% hh income |  |
| access | `usual_clinic_inp` | reported | after | 9,724 | Indicated that usual place of care is a doctor's office |  |
| access | `needmet_med_inp` | reported | after | 9,723 | Got all needed medical care (see codebook) |  |
| access | `needmet_ment_inp` | reported | after | 9,706 | Got all needed mental health care (see codebook) |  |
| access | `needmet_rx_inp` | reported | after | 9,724 | Got all needed prescription medications (see codebook) |  |
| access | `doc_any_incl_probe_inp` | reported | after | 9,715 | Any doctor visits in the past 12 months |  |
| access | `doc_num_incl_probe_inp` | reported | after | 9,715 | Number of doctor visits in the past 12 months |  |
| access | `ed_any_incl_probe_inp` | reported | after | 9,715 | Any ED visits in the past 12 months |  |
| access | `ed_num_incl_probe_inp` | reported | after | 9,715 | Number of ER visits in the past 12 months |  |
| access | `surg_any_incl_probe_inp` | reported | after | 9,714 | Any ED visits in the past 12 months |  |
| access | `surg_num_incl_probe_inp` | reported | after | 9,714 | Number of outpatient surgery visits in the past 12 months |  |
| access | `hosp_any_incl_probe_inp` | reported | after | 9,716 | Any hospitalizations in the past 12 months |  |
| access | `hosp_num_incl_probe_inp` | reported | after | 9,716 | Number of hospitalizations in the past 12 months |  |
| access | `rx_any_mod_inp` | reported | after | 9,730 | Currently taking any prescription medications (modified, see codebook) |  |
| access | `rx_num_mod_inp` | reported | after | 9,484 | Number of prescription medications currently taking (modified, see codebook) |  |
| quality | `med_qual_inp` | reported | after | 9,665 | Quality of medical care | rated quality, and preventive checks received |
| quality | `chl_chk_inp` | reported | after | 9,065 | Had cholesterol checked in the last 12 months | rated quality, and preventive checks received |
| quality | `pap_chk_inp` | reported | after | 5,339 | Had a pap smear in the last 12 months (if female) | rated quality, and preventive checks received |
| quality | `mam_chk_inp` | reported | after | 2,702 | Had a mammogram in the last 12 months (if female and aged 40+) | rated quality, and preventive checks received |
| quality | `fobt_chk_inp` | reported | after | 2,654 | Had blood stool test in the last 12 months (if aged 50+) | rated quality, and preventive checks received |
| quality | `col_chk_inp` | reported | after | 2,656 | Had colonoscopy in the last 12 months (if aged 50+) | rated quality, and preventive checks received |
| quality | `psa_chk_inp` | reported | after | 1,097 | Had a blood test for prostate cancer in last 12 months (if male and aged 50+) | rated quality, and preventive checks received |
| quality | `did_flu_inp` | reported | after | 2,661 | Had a flu shot in the last 12 months (if aged 50+) | rated quality, and preventive checks received |
| quality | `dia_dx_post_lottery_inp` | reported | after | 9,699 | Diagnosed with diabetes after the lottery (March 10th, 2008) | a disease found after the lottery: a sign that care detects disease |
| quality | `hbp_dx_post_lottery_inp` | reported | after | 9,512 | Diagnosed with hypertension after the lottery (March 10th, 2008) | a disease found after the lottery: a sign that care detects disease |
| quality | `chl_dx_post_lottery_inp` | reported | after | 9,468 | Diagnosed with high cholesterol after the lottery (March 10th, 2008) | a disease found after the lottery: a sign that care detects disease |
| quality | `dep_dx_post_lottery_inp` | reported | after | 9,621 | Diagnosed with depression after the lottery (March 10th, 2008) | a disease found after the lottery: a sign that care detects disease |
| quality | `hbp_diure_med_inp` | record | after | 9,732 | Taking any medication for high blood pressure (ETC code) | medicines recorded at the visit: a sign that a disease is being treated |
| quality | `antihyperlip_med_inp` | record | after | 9,732 | Taking at least one high cholesterol medication (ETC code) | medicines recorded at the visit: a sign that a disease is being treated |
| quality | `diabetes_med_inp` | record | after | 9,732 | Taking at least one diabetes medication (ETC code) | medicines recorded at the visit: a sign that a disease is being treated |
| quality | `antidep_med_inp` | record | after | 9,732 | Taking at least one antidepressant (ETC code) | medicines recorded at the visit: a sign that a disease is being treated |
| feature | `weight_total_inp` | design | after | 16,466 | Total weight in inperson survey (study end date: OCT 13, 2010) | survey weight, and whether the person responded |
| feature | `sample_resp_inp` | design | after | 16,466 | Responded to in-person survey | survey weight, and whether the person responded |

`oregonhie_stateprograms_vars.csv`: 59,937 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| taken up | `ohp_all_ever_inperson` | record | after | 16,466 | Ever enrolled in Medicaid from 10mar2008 until in-person interview date | whether and how long the person was actually covered by Medicaid |
| taken up | `ohp_all_ever_firstn_30sep2009` | record | after | 59,937 | Ever enrolled in Medicaid from 1st not. date (10mar2008) to 30sep2009 | whether and how long the person was actually covered by Medicaid |
| taken up | `ohp_all_mo_inperson` | record | after | 16,466 | Number of months on Medicaid from 10mar2008 until in-person interview date | whether and how long the person was actually covered by Medicaid |
| taken up | `ohp_all_mo_firstn_30sep2009` | record | after | 59,937 | Num. of months on Medicaid from 1st not. date (10mar2008) to 30sep2009 | whether and how long the person was actually covered by Medicaid |
| taken up | `ohp_all_end_inperson` | record | after | 16,466 | Enrolled in Medicaid on in-person interview date | whether and how long the person was actually covered by Medicaid |
| taken up | `ohp_all_end_30sep2009` | record | after | 59,937 | Enrolled in Medicaid on 30sep2009 | whether and how long the person was actually covered by Medicaid |
| taken up | `ohp_all_at_12m` | record | after | 46,684 | Enrolled in Medicaid at 12m survey return | whether and how long the person was actually covered by Medicaid |
| taken up | `ohp_all_mo_12m` | record | after | 46,684 | Number of month on Medicaid during 6 months prior to 12m survey return | whether and how long the person was actually covered by Medicaid |

`oregonhie_survey12m_vars.csv`: 59,937 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| taken up | `ins_any_12m` | reported | after | 18,708 | Currently have any type of insurance |  |
| taken up | `ins_ohp_12m` | reported | after | 18,708 | Currently have OHP insurance |  |
| taken up | `ins_months_12m` | reported | after | 18,785 | For how many of the last 6 months did you have insurance? |  |
| access | `usual_place_12m` | reported | after | 18,702 | Have usual place of care |  |
| access | `usual_clinic_12m` | reported | after | 17,281 | Usual place of care is clinic |  |
| access | `usual_doc_12m` | reported | after | 18,823 | Have personal doctor |  |
| access | `need_med_12m` | reported | after | 18,809 | Needed medical care in the last six months |  |
| access | `needmet_med_12m` | reported | after | 18,362 | Got all needed medical care in last 6 months, or no med care needed (original) |  |
| access | `needmet_rx_12m` | reported | after | 18,287 | Got all needed prescriptions in last 6 months, or no rx needed (original) |  |
| access | `needmet_dent_12m` | reported | after | 18,523 | Got all needed dental care in last 6 months, or no dental care needed (original) |  |
| access | `reason_care_cost_12m` | reported | after | 6,424 | Went without care (most recent): cost too much |  |
| access | `reason_care_ins_12m` | reported | after | 6,424 | Went without care (most recent): no insurance |  |
| access | `reason_care_apt_12m` | reported | after | 6,424 | Went without care (most recent): couldn't get an appointment |  |
| access | `reason_rx_cost_12m` | reported | after | 4,710 | Went without prescription medication (most recent): cost too much |  |
| access | `doc_any_12m` | reported | after | 18,818 | Any primary care visits |  |
| access | `doc_num_mod_12m` | reported | after | 18,777 | Num prim. care visits, truncated at 2*99th%ile |  |
| access | `er_any_12m` | reported | after | 18,840 | Any ER visits |  |
| access | `er_num_mod_12m` | reported | after | 18,813 | Num of ER visits, truncated at 2*99th%ile |  |
| access | `hosp_any_12m` | reported | after | 18,879 | Any hospital visits |  |
| access | `hosp_num_mod_12m` | reported | after | 18,849 | Number hospital visits, truncated at 2*99th%ile |  |
| access | `rx_any_12m` | reported | after | 14,685 | Currently taking any prescription medications |  |
| access | `rx_num_mod_12m` | reported | after | 14,676 | Number of prescription meds currently taking, truncated at 2*99th percentile |  |
| quality | `med_qual_12m` | reported | after | 18,699 | Quality of medical care recieved in past 6 months |  |
| quality | `med_qual_bin_12m` | reported | after | 13,022 | Quality of medical care recieved in past 6 months (bins) |  |
| quality | `chl_chk_12m` | reported | after | 18,724 | Ever had cholesterol checked |  |
| quality | `dia_chk_12m` | reported | after | 18,713 | Ever had diabetes checked |  |
| quality | `mam_chk_12m` | reported | after | 11,146 | Ever had a mammogram |  |
| quality | `pap_chk_12m` | reported | after | 11,135 | Ever had a pap smear |  |
| quality | `smk_quit_12m` | reported | after | 7,924 | Advised by a health professional to quit smoking |  |
| quality | `er_noner_12m` | reported | after | 18,853 | Used ER for non-ER care |  |
| quality | `dia_rx_12m` | reported | after | 15,610 | Last six months, have you taken medication for: Diabetes/Sugar diabetes |  |
| quality | `hbp_rx_12m` | reported | after | 16,126 | Last six months, have you taken medication for: High blood pressure |  |
| quality | `chl_rx_12m` | reported | after | 15,678 | Last six months, have you taken medication for: High Cholesterol |  |
| quality | `dep_rx_12m` | reported | after | 16,271 | Last six months, have you taken medication for: Depression or Anxiety |  |
| quality | `ast_rx_12m` | reported | after | 15,551 | Last six months, have you taken medication for: Asthma |  |
| cost | `cost_any_oop_12m` | reported | after | 18,759 | Any out of pocket costs for medical care in the past 6 months |  |
| cost | `cost_tot_oop_12m` | reported | after | 18,199 | Total out of pocket costs for medical care, last 6 months |  |
| cost | `cost_doc_oop_12m` | reported | after | 17,160 | Out of pocket costs for doctors visits, clinics or health centers, past 6 months |  |
| cost | `cost_er_oop_12m` | reported | after | 16,702 | Out of pocket costs for emergency room or overnight hospital care, past 6 months |  |
| cost | `cost_rx_oop_12m` | reported | after | 17,159 | Out of pocket costs for prescription medicine, past 6 months |  |
| cost | `cost_oth_oop_12m` | reported | after | 16,312 | Out of pocket costs for other medical care, past 6 months |  |
| cost | `cost_any_owe_12m` | reported | after | 18,775 | Currently owe money for medical expenses |  |
| cost | `cost_tot_owe_12m` | reported | after | 15,391 | Total amount currently owed for medical expenses |  |
| cost | `cost_borrow_12m` | reported | after | 18,746 | Borrowed money/skipped bills to pay health care bills in last 6 months? |  |
| cost | `cost_refused_12m` | reported | after | 18,066 | Have you been refused care because you owed money for a past treatment? |  |
| health | `health_gen_12m` | reported | after | 18,717 | Overall health |  |
| health | `health_gen_bin_12m` | reported | after | 18,717 | Overall health (bins) |  |
| health | `health_chg_12m` | reported | after | 18,764 | How has your health changed: past 6 months |  |
| health | `baddays_phys_12m` | reported | after | 17,132 | Number of days (out of past 30) when physical health not good |  |
| health | `baddays_ment_12m` | reported | after | 17,281 | Number of days (out of past 30) when mental health not good |  |
| health | `baddays_tot_12m` | reported | after | 17,508 | Number of days (out of past 30) when poor health impaired regular activities |  |
| health | `health_work_12m` | reported | after | 18,672 | Physical, mental or emotional problem currently limits ability to work |  |
| health | `dep_interest_12m` | reported | after | 18,674 | How often have you been disinterested in doing things (past 2 weeks) |  |
| health | `dep_sad_12m` | reported | after | 18,716 | How often have you felt down, depressed, hopeless (past 2 weeks) |  |
| health | `happiness_12m` | reported | after | 18,753 | Current overall happiness |  |
| habit | `smk_ever_12m` | reported | after | 18,634 | Have you smoked at least 100 cigarettes in your entire life? |  |
| habit | `smk_curr_12m` | reported | after | 18,507 | Do you currently smoke cigarettes? |  |
| habit | `smk_avg_mod_12m` | reported | after | 16,230 | Average number of cigarettes smoked per day, truncated at 2*99th%ile |  |
| habit | `physical_act_12m` | reported | after | 18,646 | Physical activity, compared to those same age |  |
| feature | `weight_12m` | design | after | 46,684 | Final 12-month weights | survey weight, and whether the person responded |
| feature | `sample_12m_resp` | design | after | 59,937 | 12 Month Mail Survey Responder | survey weight, and whether the person responded |

### Kenya malaria drug subsidy trial (Cohen, Dupas and Schaner, 2015)

**Kind of lever:** price at the point of care.

**Design:** Households were given by chance a price for the malaria drug (ACT) at the study shop: 40, 60, 100 or 500 Kenyan shillings for an adult dose. Crossed with the price, some households received vouchers for a rapid diagnostic test (free, at 15 shillings, or at 15 shillings with a rebate). The households at 500 shillings received no test voucher.

**Source of this description:** Column labels and the Readme PDF in the data folder, read on 2026-11-19. The Readme does not say which price is the unsubsidised one. If it is 500 shillings, as the AI recalls from the paper without having re-read it, the other prices are subsidies of 92%, 88% and 80% (1 - price/500).

**Can be calculated directly** (groups formed by chance):

- The chance that a household uses the drug voucher at each price: how use falls as the price rises (access).
- Among people who take the drug, the share who test positive, at each price: whether a higher price screens out people who do not need the drug (quality of targeting).
- The effect of a test voucher on both.
- Subsidy money per extra treated case: the subsidy is the unsubsidised price minus the assigned price.

**Can only be inferred** (needs more assumptions):

- Health results of being treated or not: the files have reports of illness, not of recovery.
- Anything about habits: none is recorded.

`ACT_AllMain_FINAL_pub.csv`: 2,231 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `coartemprice` | design | design | 2,231 | RCT arm: assigned ACT price during study period |  |
| lever | `rdt_any` | design | design | 2,231 | RCT arm: received RDT vouchers |  |
| lever | `rdt_free` | design | design | 2,231 | RCT arm: received free RDT vouchers |  |
| lever | `rdt_15` | design | design | 2,231 | RCT arm: received RDT vouchers at 15Ksh |  |
| lever | `rdt_15r` | design | design | 2,231 | RCT arm: received RDT vouchers at 15Ksh with 15 Ksh rebate on ACT price if +ve |  |
| lever | `ex_post` | design | design | 2,231 | RCT arm: sampled for ex-post RDT |  |
| lever | `totstrata` | design | design | 2,231 | Randomization stratum |  |
| access | `sought_treat` | record | after | 2,231 | from pharma logs: sought treatment at chemist with vouchers | from shop logs: what the household did with its vouchers |
| access | `used_act` | record | after | 2,231 | admin data: used ACT voucher, 1st log entry for the hh (before endline) | from shop logs: what the household did with its vouchers |
| access | `used_rdt` | record | after | 2,231 | admin data: used RDT voucher, 1st log entry for the hh (before endline) | from shop logs: what the household did with its vouchers |
| access | `num_actv` | record | after | 917 | Admin data: number of ACT vouchers redeemed over entire course of study | from shop logs: what the household did with its vouchers |
| access | `used_act_adult` | record | after | 2,231 | admin data: used ACT voucher for adult (>14), 1st log entry for the hh (before e | from shop logs: what the household did with its vouchers |
| access | `used_act_teen` | record | after | 2,231 | admin data: used ACT voucher for teen (10-14), 1st log entry for the hh (before  | from shop logs: what the household did with its vouchers |
| access | `used_act_kid` | record | after | 2,231 | admin data: used ACT voucher for child (5-9), 1st log entry for the hh (before e | from shop logs: what the household did with its vouchers |
| access | `used_act_baby` | record | after | 2,231 | admin data: used ACT voucher for baby (<=4), 1st log entry for the hh (before en | from shop logs: what the household did with its vouchers |
| quality | `rdt_pos` | test | after | withheld | from pharma logs: 1st RDT positive | whether the person treated really had malaria: the measure of whether the drug reaches the right people. Count withheld: filled only for households that used a test voucher, which only the voucher groups could do. |
| quality | `LOG_mal_prob21` | mixed | after | 913 | predicted malaria proba. (based on symptoms in pharma log), 1st log entry for hh | a malaria chance predicted by the study team from symptoms |
| health | `E_tabJ_illness` | reported | after | 2,097 | from endline: any illness episode reported at endline |  |
| health | `B_mal_episode` | reported | before | 2,231 | baseline table C: any malaria episode in hh |  |
| health | `B_mal_ct` | reported | before | 2,231 | baseline table C: total malaria episodes in hh |  |
| cost | `B_antimal_cost` | reported | before | 1,043 | from baseline: average cost across malaria episodes for which cost provided |  |
| access | `base_mtest` | reported | before | 2,193 | from baseline: someone took either RDT or microscopy test in past month | B_dist_km and dist_clinic are distances, measured by the study |
| access | `B_heard_act` | reported | before | 2,219 | from baseline: heard of ACTs | B_dist_km and dist_clinic are distances, measured by the study |
| access | `B_dist_km` | reported | before | 2,230 | distance (km) from household to study chemist | B_dist_km and dist_clinic are distances, measured by the study |
| access | `dist_clinic` | reported | before | 2,227 | distance to closest health center | B_dist_km and dist_clinic are distances, measured by the study |

`ACT_BaselineMal_FINAL_pub.csv`: 3,364 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| access | `took_act` | reported | before | 2,650 | Took ACT |  |
| access | `no_antimal` | reported | before | 2,650 | No Antimalarial Taken |  |
| access | `drugs_public` | reported | before | 3,364 | got_drugs==1 \| got_drugs==2 |  |
| access | `drugs_chemist` | reported | before | 3,364 | got_drugs==3 |  |
| cost | `antimal_cost` | reported | before | 2,265 | from baseline: average cost across malaria episodes for which antimalarial taken |  |

`ACT_IllLvlMainWithMalProbs_FINAL_pub.csv`: 5,608 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `coartemprice` | design | design | 5,608 | RCT arm: assigned ACT price during study period |  |
| lever | `rdt_any` | design | design | 5,608 | RCT arm: received RDT vouchers |  |
| access | `care_chem` | reported | after | 5,495 | J5: went to chemist | one row per illness episode reported at the end |
| access | `care_hc` | reported | after | 5,495 | J5: went to facility (J5<=23) | one row per illness episode reported at the end |
| access | `care_nothing` | reported | after | 5,495 | J5: did nothing | one row per illness episode reported at the end |
| access | `took_maltest` | reported | after | 5,495 | J7: took malaria test | one row per illness episode reported at the end |
| access | `took_rdt` | reported | after | 5,495 | J7: took RDT test | one row per illness episode reported at the end |
| access | `took_micro` | reported | after | 5,495 | J7: took microscopy test | one row per illness episode reported at the end |
| access | `took_act` | reported | after | 5,495 | episode treated with an ACT | one row per illness episode reported at the end |
| access | `took_antimal` | reported | after | 5,495 | episode treated with any antimalarial | one row per illness episode reported at the end |
| access | `took_act_hc` | reported | after | 5,495 | Used an ACT obtained at Health center | one row per illness episode reported at the end |
| access | `took_act_chem` | reported | after | 5,495 | Used an ACT obtained at chemist | one row per illness episode reported at the end |
| access | `used_act_v` | record | after | 5,495 | used an ACT voucher for this episode |  |
| quality | `took_antibio` | reported | after | 5,495 | episode treated with antibiotic |  |
| quality | `took_subst` | reported | after | 5,495 | Used a substandard malaria drug |  |
| quality | `used_act_pos` | test | after | withheld | used ACT and ex-post RDT was positive | Count withheld: filled only for the group sampled for a test after treatment. |
| quality | `mal_prob` | mixed | after | 5,219 | Predicted probability WITH FEVER, WITH AGE (INTERAC 14) |  |

`ACT_NonProjectTxns_FINAL_pub.csv`: 1,688 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| cost | `price_antimal` | record | after | 1,644 | price paid for antimalarial | other malaria drugs bought at shops; no household number in this file |
| cost | `c3c_med1_total_cost` | record | after | 1,683 | Total amount paid for medication 1 | other malaria drugs bought at shops; no household number in this file |
| quality | `c3d_med1_full_dose` | record | after | 1,685 | Did patient buy full dose? 1=yes, 2=no | whether a full dose was bought |

`ACT_PharmLogPos_FINAL_pub.csv`: 8,924 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| access | `used_act` | record | after | 8,924 | admin data: used ACT voucher, 1st log entry for the hh (before endline) | one row per shop visit with a voucher |
| access | `used_rdt` | record | after | 8,924 | admin data: used RDT voucher (before endline) | one row per shop visit with a voucher |
| quality | `rdt_pos` | test | after | withheld | admin data: tested RDT positive | Count withheld: filled only for shop visits where a test voucher was used. |

### RAND Health Insurance Experiment, teaching extract

**Kind of lever:** price at the point of care.

**Design:** Families were put by chance into insurance plans that differ in the share of the bill the family pays (`coins`: 0, 25, 50 or 95 percent; the value 100 is also in the file and its meaning was not looked up) and in the yearly limit on what the family pays.

**Source of this description:** Variable descriptions from the documentation of the R package sampleSelection, read on 2026-11-19 through the fetch tool. The file itself has no labels. The documentation does not say when the health measures were taken; list_effectiveness_measures.py checks whether they change within a person.

**Can be calculated directly** (groups formed by chance):

- Average yearly spending by type, and visits and hospital admissions, at each coinsurance rate (cost, access).
- The chance of any medical spending in a year at each rate.

**Can only be inferred** (needs more assumptions):

- Effects on health: only if the health measures were taken after the plans started (see the check in the output).
- Anything about habits: none is recorded in this extract.

`RandHIE.csv`: 16,091 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| lever | `plan` | design | design | 16,091 |  | plan number; coinsurance rate; individual deductible plan; maximum expenditure offer; participation incentive payment |
| lever | `coins` | design | design | 16,091 |  | plan number; coinsurance rate; individual deductible plan; maximum expenditure offer; participation incentive payment |
| lever | `idp` | design | design | 16,091 |  | plan number; coinsurance rate; individual deductible plan; maximum expenditure offer; participation incentive payment |
| lever | `mdeoff` | design | design | 16,086 |  | plan number; coinsurance rate; individual deductible plan; maximum expenditure offer; participation incentive payment |
| lever | `pioff` | design | design | 16,086 |  | plan number; coinsurance rate; individual deductible plan; maximum expenditure offer; participation incentive payment |
| cost | `meddol` | record | after | 16,091 |  | covered expenses: all medical, outpatient, drugs, supplies, psychotherapy, inpatient; binexp = 1 if any medical expense |
| cost | `outpdol` | record | after | 16,091 |  | covered expenses: all medical, outpatient, drugs, supplies, psychotherapy, inpatient; binexp = 1 if any medical expense |
| cost | `drugdol` | record | after | 16,091 |  | covered expenses: all medical, outpatient, drugs, supplies, psychotherapy, inpatient; binexp = 1 if any medical expense |
| cost | `suppdol` | record | after | 16,091 |  | covered expenses: all medical, outpatient, drugs, supplies, psychotherapy, inpatient; binexp = 1 if any medical expense |
| cost | `mentdol` | record | after | 16,091 |  | covered expenses: all medical, outpatient, drugs, supplies, psychotherapy, inpatient; binexp = 1 if any medical expense |
| cost | `inpdol` | record | after | 16,091 |  | covered expenses: all medical, outpatient, drugs, supplies, psychotherapy, inpatient; binexp = 1 if any medical expense |
| cost | `binexp` | record | after | 16,091 |  | covered expenses: all medical, outpatient, drugs, supplies, psychotherapy, inpatient; binexp = 1 if any medical expense |
| access | `mdvis` | record | after | 16,091 |  | visits to physicians, to other providers, psychotherapy visits, hospital admissions, per year |
| access | `notmdvis` | record | after | 16,091 |  | visits to physicians, to other providers, psychotherapy visits, hospital admissions, per year |
| access | `mentvis` | record | after | 16,091 |  | visits to physicians, to other providers, psychotherapy visits, hospital admissions, per year |
| access | `totadm` | record | after | 16,091 |  | visits to physicians, to other providers, psychotherapy visits, hospital admissions, per year |
| health | `ghindx` | reported | unknown | 11,979 |  | general health index, mental health index, number of chronic diseases, physical limitation, self-rated health; one value per person, the same in every study year (checked in the output); the documentation does not say when it was taken |
| health | `mhi` | reported | unknown | 16,091 |  | general health index, mental health index, number of chronic diseases, physical limitation, self-rated health; one value per person, the same in every study year (checked in the output); the documentation does not say when it was taken |
| health | `disea` | reported | unknown | 16,091 |  | general health index, mental health index, number of chronic diseases, physical limitation, self-rated health; one value per person, the same in every study year (checked in the output); the documentation does not say when it was taken |
| health | `physlm` | reported | unknown | 16,091 |  | general health index, mental health index, number of chronic diseases, physical limitation, self-rated health; one value per person, the same in every study year (checked in the output); the documentation does not say when it was taken |
| health | `hlthg` | reported | unknown | 16,091 |  | general health index, mental health index, number of chronic diseases, physical limitation, self-rated health; one value per person, the same in every study year (checked in the output); the documentation does not say when it was taken |
| health | `hlthf` | reported | unknown | 16,091 |  | general health index, mental health index, number of chronic diseases, physical limitation, self-rated health; one value per person, the same in every study year (checked in the output); the documentation does not say when it was taken |
| health | `hlthp` | reported | unknown | 16,091 |  | general health index, mental health index, number of chronic diseases, physical limitation, self-rated health; one value per person, the same in every study year (checked in the output); the documentation does not say when it was taken |
| feature | `xage` | record | before | 16,091 |  | age, sex, race of household head, family income, education of household head, family size, site, study year, took the baseline physical |
| feature | `female` | record | before | 16,091 |  | age, sex, race of household head, family income, education of household head, family size, site, study year, took the baseline physical |
| feature | `black` | record | before | 16,091 |  | age, sex, race of household head, family income, education of household head, family size, site, study year, took the baseline physical |
| feature | `income` | record | before | 16,091 |  | age, sex, race of household head, family income, education of household head, family size, site, study year, took the baseline physical |
| feature | `educdec` | record | before | 16,087 |  | age, sex, race of household head, family income, education of household head, family size, site, study year, took the baseline physical |
| feature | `num` | record | before | 16,091 |  | age, sex, race of household head, family income, education of household head, family size, site, study year, took the baseline physical |
| feature | `site` | record | before | 16,091 |  | age, sex, race of household head, family income, education of household head, family size, site, study year, took the baseline physical |
| feature | `year` | record | before | 16,091 |  | age, sex, race of household head, family income, education of household head, family size, site, study year, took the baseline physical |
| feature | `tookphys` | record | before | 16,091 |  | age, sex, race of household head, family income, education of household head, family size, site, study year, took the baseline physical |

### NHANES 2017-2018 with linked death records

**Kind of lever:** no lever (survey).

**Design:** A national survey with blood tests, linked to death records. Nothing was assigned by chance, so differences between groups are associations, not effects of a lever.

**Source of this description:** NCHS file documentation named in the manifest.

**Can be calculated directly:** nothing, because no groups were formed by chance.

**Can only be inferred** (needs more assumptions):

- How the chance of death within about three years differs with the cotinine level, for people of the same age and sex. This is an association: smokers differ from non-smokers in other ways too.

`BIOPRO_J.csv`: 5,130 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| health | `LBXSATSI` | test | after | 4,708 | Alanine Aminotransferase (ALT) (U/L) |  |
| health | `LBXSASSI` | test | after | 4,690 | Aspartate Aminotransferase (AST) (U/L) |  |
| health | `LBXSGTSI` | test | after | 4,708 | Gamma Glutamyl Transferase (GGT) (IU/L) |  |
| health | `LBXSAPSI` | test | after | 4,709 | Alkaline Phosphatase (ALP) (IU/L) |  |
| health | `LBXSGL` | test | after | 4,707 | Glucose, refrigerated serum (mg/dL) |  |
| health | `LBXSCH` | test | after | 4,709 | Cholesterol, refrigerated serum (mg/dL) |  |
| health | `LBXSTR` | test | after | 4,707 | Triglycerides, refrig serum (mg/dL) |  |
| health | `LBXSCR` | test | after | 4,709 | Creatinine, refrigerated serum (mg/dL) |  |
| health | `LBXSBU` | test | after | 4,707 | Blood Urea Nitrogen (mg/dL) |  |
| health | `LBXSUA` | test | after | 4,707 | Uric acid (mg/dL) |  |
| health | `LBXSAL` | test | after | 4,711 | Albumin, refrigerated serum (g/dL) |  |
| health | `LBXSTB` | test | after | 4,709 | Total Bilirubin (mg/dL) |  |

`COT_J.csv`: 6,340 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| habit | `LBXCOT` | test | after | 5,668 | Cotinine, Serum (ng/mL) | nicotine markers in blood; 'after' has no meaning here because there is no lever |
| habit | `LBXHCT` | test | after | 5,668 | Hydroxycotinine, Serum (ng/mL) | nicotine markers in blood; 'after' has no meaning here because there is no lever |

`DEMO_J.csv`: 7,403 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| feature | `RIDAGEYR` | record | before | 7,403 | Age in years at screening |  |
| feature | `RIAGENDR` | record | before | 7,403 | Gender |  |
| feature | `RIDRETH3` | record | before | 7,403 | Race/Hispanic origin w/ NH Asian |  |
| feature | `DMDEDUC2` | record | before | 4,457 | Education level - Adults 20+ |  |
| feature | `INDFMPIR` | record | before | 6,402 | Ratio of family income to poverty |  |
| feature | `WTMEC2YR` | record | before | 7,403 | Full sample 2 year MEC exam weight |  |
| feature | `SDMVPSU` | record | before | 7,403 | Masked variance pseudo-PSU |  |
| feature | `SDMVSTRA` | record | before | 7,403 | Masked variance pseudo-stratum |  |

`NHANES_2017_2018_MORT_2019_PUBLIC.dat`: 7,403 training rows.

| Kind | Column | Source | When | Present | Label in the file | Note by the AI |
|---|---|---|---|---|---|---|
| health | `mortstat` | record | after | 4,647 |  | alive or dead, leading cause, months of follow-up, diabetes or high blood pressure named on the death record |
| health | `ucod_leading` | record | after | 113 |  | alive or dead, leading cause, months of follow-up, diabetes or high blood pressure named on the death record |
| health | `permth_exm` | record | after | 4,401 |  | alive or dead, leading cause, months of follow-up, diabetes or high blood pressure named on the death record |
| health | `permth_int` | record | after | 4,647 |  | alive or dead, leading cause, months of follow-up, diabetes or high blood pressure named on the death record |
| health | `diabetes` | record | after | 113 |  | alive or dead, leading cause, months of follow-up, diabetes or high blood pressure named on the death record |
| health | `hyperten` | record | after | 113 |  | alive or dead, leading cause, months of follow-up, diabetes or high blood pressure named on the death record |

