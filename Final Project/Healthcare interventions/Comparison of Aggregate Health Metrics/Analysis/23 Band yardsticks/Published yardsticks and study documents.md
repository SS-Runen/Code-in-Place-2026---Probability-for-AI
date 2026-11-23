# Published yardsticks and study documents for the bands

Written by the AI on 2026-11-20 for the student's questions of entries 123 and 124 of `AI use and decision record.md`. The numbers from the training copies are in `band_yardsticks output.txt` and `Band yardsticks from the data.md` in this folder. This file holds what the two studies' own documents and published guidance say. It sets no band. The decision is the student's.

**No result of the two studies is given here.** The documents below also report how the outcomes differed between the study groups in the whole sample. Those results cover the people of the locked test sets, so the AI left them out.

## How each source was read

| Mark | Meaning |
|---|---|
| read | The AI read the text itself: a file on this computer, or the text of a PDF fetched on 2026-11-20 |
| quoted | A helper AI tool opened the page on 2026-11-20 and returned its wording. The AI saw those quoted sentences, not the page |
| summary | Only the summary of a web search was seen. The source itself was not opened |
| not read | The source could not be opened |

Copies of fetched PDFs lie in the tool's own cache, outside the project. Nothing was added to `Data downloads`.

## 1. The studies' own documents

### Illinois Workplace Wellness Study

| Source | Mark | What it says that bears on a band |
|---|---|---|
| Jones, Molitor and Reif (2019), the paper on disk | read | Rewards for completing every part of the first year ran from $50 to $350, by random assignment. The programme cost $271 per participant on average. The first year cost $152 per person assigned to the programme (271 × 0.56); the authors call this a low estimate, because paid time off and fixed costs are left out |
| Same paper | read | It cites Baicker, Cutler and Song (2010): medical spending fell by $3.27, and the cost of absence by $2.73, for every dollar spent on wellness programmes. It also cites a 2015 survey with an average cost of $693 per employee for such programmes |
| Same paper | read | It uses no band. It judges a finding of no effect by asking which sizes reported by earlier studies lie outside its confidence range |
| Reif, Chan, Jones, Payne and Molitor (2020), public-access copy | read | It uses no band. It judges its precision by the smallest effect it could have detected, calculated after the data were in; those numbers are in a supplement, which was not read. It states that the study could detect clinically meaningful effects and gives no size in the main text. To sum up a family of outcomes it divides each estimate by the outcome's standard deviation and averages |
| Column label in `biometrics.csv` | read | High blood pressure is 130/80 or above |

Arithmetic by the AI from the two cost figures: $152 a year is **$12.67 a month** per person offered; a fall in spending below that does not repay the first year. The earlier claim of $3.27 per dollar would be 3.27 × 152 = $497.04 a year, or **$41.42 a month**.

### Oregon Health Insurance Experiment

| Source | Mark | What it says that bears on a band |
|---|---|---|
| Analysis plan for the in-person interviews, 16 April 2012 (Baicker and others) | read | It uses no band. The AI found no smallest size the study planned to detect: a search of the text for "power calculation", "minimum detectable" and "detectable" gave nothing. The plan says it was written before outcomes were compared between the groups |
| Same plan | read | It states each difference in two ways: for everyone drawn (the offer), and for a person who gained coverage because of the draw (the difference divided by the gain in coverage) |
| Same plan | read | To sum up a domain it divides each estimate by the control group's standard deviation and averages. The plan names two drawbacks: every outcome gets the same weight, and the unit is hard to interpret |
| Same plan | read | The authors wrote that they might expect blood pressure to fall among people with hypertension, and not much change among people with normal blood pressure |
| Same plan; in-person codebook on disk | read | Money is judged by three measures: any out-of-pocket spending, the average amount, and "catastrophic" spending, defined as out-of-pocket spending above 30% of household income (the plan follows King and others, 2009, and notes that other studies use other shares). For its own analysis the study removed amounts above twice the 99th percentile |
| In-person codebook on disk | read | Blood pressure is the average of three readings by a machine. The spending column leaves out dental care and insurance premiums |
| User guide on disk | read | Among the conditions for coverage were an income below the federal poverty level and assets below $2,000 |
| Registry page of the trial (AEA RCT Registry, trial 28) | quoted | The page has a field for the smallest detectable effect; no value was in the text the tool returned |

## 2. Health bodies and medical research

| Source | Mark | What it says |
|---|---|---|
| Blood Pressure Lowering Treatment Trialists' Collaboration (2021), abstract | quoted | In 48 randomised trials with 344,716 people, lowering systolic blood pressure by 5 mm Hg with medicines lowered the risk of a major cardiovascular event by about 10%. Hazard ratios: 0.91 (95% range 0.89 to 0.94) without earlier cardiovascular disease, 0.89 (0.86 to 0.92) with it. This held also at normal blood pressure |
| Prospective Studies Collaboration (Lewington and others, 2002), abstract | quoted | In 61 observational studies with one million adults, at ages 40 to 69 a usual systolic blood pressure lower by 20 mm Hg went with a stroke death rate less than half as high, and with half the death rate from coronary heart disease |
| Healthy People 2030, "Target-setting methods" (U.S. Department of Health and Human Services, Office of Disease Prevention and Health Promotion) | quoted | The department sets national health targets by named methods. For a share in percent: a change equal to Cohen's h of 0.1 or 0.2, chosen because from a share of 50% they equal an improvement of 10% or 20%. Another method is a percent improvement, most often 10% or 20% of the starting value. Another: the smallest change that is statistically significant at the 0.05 level |
| Kruschke (2018) | read | For deciding that a difference is "practically zero", the article uses plus or minus 0.1 standard deviations, half of what Cohen called a small effect. It calls this a fallback for cases where an effect cannot be tied to its real-world consequences |
| 2009 poverty guidelines of the U.S. Department of Health and Human Services | summary | $10,830 a year for one person, $22,050 for four |
| World Health Organization, global targets for noncommunicable diseases to 2025 | summary | A 25% relative reduction in the share of people with raised blood pressure and a 30% relative reduction in tobacco use, over about 15 years |
| Commonwealth Fund, definition of "underinsured" | summary | Out-of-pocket costs of 10% of household income or more; 5% or more for people below twice the poverty level |
| NICE guideline NG136 (hypertension in adults), methods | not read | The pages refused automated reading. Whether NICE names a smallest important difference for blood pressure is not known to the AI |
| Lakens, Scheel and Isager (2018) | not read | The publisher's page refused automated reading; only the bibliographic details were confirmed |

Arithmetic by the AI from the second line, if a twofold difference per 20 mm Hg holds in equal steps: 5 mm Hg lower goes with a death rate lower by 16% (1 − 2^(−5/20)), and 2 mm Hg lower with 6.7%. The AI remembered a sentence of that article about 2 mm Hg; it is not in the abstract and was not confirmed.

The first line is about lowering blood pressure in a person by treatment. The second is about differences between people over many years. Neither is about a difference between a group that was offered a programme and a group that was not.

## 3. What these sources give for each outcome

Present bands: 5 mm Hg, 5 points, $58.30 a month, $61.32 a year (entries 68 to 83). The column "rule of the health department" is the AI's application of the Healthy People 2030 methods to the training copies: for a share, the change equal to Cohen's h of 0.1 (downward / upward); for dollars, 10% of the average. All numbers of the last three columns are from `band_yardsticks output.txt`. Rows 7 to 12 were brought up to date on 2026-11-20, after households with three names on the lottery list had been left out of the Oregon comparisons (entries 138 and 139); the Illinois rows are unchanged.

| # | Outcome | Present band | Published or study yardstick | Rule of the health department | Smallest true difference the test set would detect 4 times in 5 |
|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure | 5 mm Hg | 5 mm Hg (treatment trials, about 10% fewer major cardiovascular events) | none for an average | 4.44 mm Hg |
| 2 | Illinois high blood pressure | 5 points | none found | 4.99 / 4.99 points | 15.15 points |
| 3 | Illinois monthly spending | $58.30 | $12.67 (programme cost); $41.42 (earlier claim) | $58.59 | $266.87 |
| 4 | Illinois any spending | 5 points | none found | 3.13 / 2.73 points | 6.31 points |
| 5 | Illinois any primary-care visit | 5 points | none found | 4.75 / 4.88 points | 10.59 points |
| 6 | Illinois current smoker | 5 points | none found | 2.14 / 2.58 points | 3.00 points |
| 7 | Oregon systolic blood pressure | 5 mm Hg | 5 mm Hg (as row 1) | none for an average | 2.10 mm Hg |
| 8 | Oregon high blood pressure | 5 points | none found | 4.77 / 4.90 points | 6.39 points |
| 9 | Oregon out-of-pocket spending | $61.32 | the study judges hardship by a share of income (30%), not by a difference in dollars | $60.27 | $243.12 |
| 10 | Oregon any out-of-pocket spending | 5 points | none found | 4.97 / 4.90 points | 6.24 points |
| 11 | Oregon got all needed care | 5 points | none found | 4.89 / 4.76 points | 5.99 points |
| 12 | Oregon cholesterol checked | 5 points | none found | 4.41 / 4.62 points | 5.75 points |

## 4. What was not found

- Neither study states a band, or a smallest difference that matters, for any of the twelve outcomes in the documents read.
- No published smallest important difference was found for the eight yes-or-no outcomes. The method of the health department is general; it was not written for these outcomes.
- The supplements of both Illinois papers and of the Oregon paper were not read. (That is the state of 2026-11-20. On 2026-11-23, at the student's question, the AI read parts of the online appendix of Jones, Molitor and Reif (2019) and two result tables of Reif and others (2020); decision record, entries 192 and 193. Nothing else in this document was changed, and it still gives no result of the two studies.)
- The search was made on one day by the AI. A source not listed here was not looked at.

## 5. References

Baicker, K., Cutler, D., & Song, Z. (2010). Workplace wellness programs can generate savings. *Health Affairs, 29*(2), 304–311. (As cited by Jones et al., 2019; the article itself was not read.)

Baicker, K., Taubman, S., Allen, H., Bernstein, M., Gruber, J., Newhouse, J. P., Schneider, E., Wright, B., Zaslavsky, A., Finkelstein, A., & the Oregon Health Study Group. (2012, April 16). *The Oregon Health Insurance Experiment: Evidence from the in-person interviews. Analysis plan*. AEA RCT Registry, trial 28. https://www.socialscienceregistry.org/trials/28

Blood Pressure Lowering Treatment Trialists' Collaboration. (2021). Pharmacological blood pressure lowering for primary and secondary prevention of cardiovascular disease across different levels of blood pressure: An individual participant-level data meta-analysis. *The Lancet, 397*(10285), 1625–1636. https://doi.org/10.1016/S0140-6736(21)00590-0

Jones, D., Molitor, D., & Reif, J. (2019). What do workplace wellness programs do? Evidence from the Illinois Workplace Wellness Study. *The Quarterly Journal of Economics, 134*(4), 1747–1791. https://doi.org/10.1093/qje/qjz023

King, G., Gakidou, E., Imai, K., Lakin, J., Moore, R. T., Nall, C., Ravishankar, N., Vargas, M., Téllez-Rojo, M. M., Hernández Ávila, J. E., Hernández Ávila, M., & Hernández Llamas, H. (2009). Public policy for the poor? A randomised assessment of the Mexican universal health insurance programme. *The Lancet, 373*, 1447–1454. (As cited by the Oregon analysis plan; the article itself was not read.)

Kruschke, J. K. (2018). Rejecting or accepting parameter values in Bayesian estimation. *Advances in Methods and Practices in Psychological Science, 1*(2), 270–280. https://doi.org/10.1177/2515245918771304

Lakens, D., Scheel, A. M., & Isager, P. M. (2018). Equivalence testing for psychological research: A tutorial. *Advances in Methods and Practices in Psychological Science, 1*(2), 259–269. https://doi.org/10.1177/2515245918770963 (Not read.)

Lewington, S., Clarke, R., Qizilbash, N., Peto, R., Collins, R., & Prospective Studies Collaboration. (2002). Age-specific relevance of usual blood pressure to vascular mortality: A meta-analysis of individual data for one million adults in 61 prospective studies. *The Lancet, 360*(9349), 1903–1913. https://doi.org/10.1016/S0140-6736(02)11911-8

Office of Disease Prevention and Health Promotion. (n.d.). *Target-setting methods*. Healthy People 2030. U.S. Department of Health and Human Services. Retrieved November 20, 2026, from https://odphp.health.gov/healthypeople/objectives-and-data/data-sources-and-methods/target-setting-methods

Reif, J., Chan, D., Jones, D., Payne, L., & Molitor, D. (2020). Effects of a workplace wellness program on employee health, health beliefs, and medical use: A randomized clinical trial. *JAMA Internal Medicine, 180*(7), 952–960. https://doi.org/10.1001/jamainternmed.2020.1321
