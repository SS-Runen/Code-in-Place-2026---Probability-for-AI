# Other trials of similar levers: what was searched, what was read, what was found

Written by the AI (Claude) on 2026-11-21 at the student's order (decision record, entries 150 and 152), and extended the same day after the student downloaded the report of the Accelerated Benefits Demonstration (entry 154). It serves baseline 3 of the list in entry 151: what other randomised trials of a similar lever found. The numbers of this file that can be used as a start value are in `earlier_trials.csv`; what they give as curves is in `Start values from other trials.md`. This file chooses no start value. That decision is the student's.

**No result of the two studies of this project is given here.** Their published results cover the people of the locked test sets. Where a source below also reports or sums up such a result, the AI left that part out and says so.

## How each source was read

| Mark | Meaning |
|---|---|
| read | The AI read the text itself on 2026-11-21: the abstract as PubMed gives it, and for two papers and one report the parts of a longer text that the table names |
| not read | The source could not be opened; only what another source says about it is known |

The texts were fetched into a scratch folder outside the project and are not kept. Anyone can fetch them again with the PubMed numbers (PMID) in section 6. Nothing was added to `Data downloads`.

## 1. What was searched

- **PubMed**, through its public search interface (no account; no name or address was sent), with 21 search terms. The terms are listed in section 7.
- **One web search** for the report of the Accelerated Benefits Demonstration.
- **That report itself.** The government's copy refused automated reading (error 403), and the AI's helper tool was not permitted to fetch the publisher's PDF. The student then downloaded the PDF from the publisher (https://www.mdrc.org/sites/default/files/full_528.pdf) and saved it in `Data downloads` as `The Accelerated Benefits Demonstration and Evaluation Project .pdf` (822,050 bytes, 132 pages; SHA-256 `50a5eba182c3e935052397ab88f84c4765ab48c4983aabdec333b9e8c7a58ee8`). It is Volume 1. The AI turned it into text and read its tables ES.1, 5.1, 5.2 and 5.3 and the paragraphs that a search of the text brought up, not every page. Volume 2, with the appendix tables, was not read.
- **Two longer texts on PubMed Central:** the page of Song and Baicker (2019) and the author manuscript of Song and Baicker (2021). The AI read their tables and the paragraphs that a search of the text brought up, not every paragraph. A helper AI tool opened the first page and returned its tables; the AI then fetched the page text and read the same rows itself. They agreed.
- **Limits.** The search was made on one day. The AI built the search terms from trials it already knew by name, so trials it does not know of are probably missing. A source not listed here was not looked at. Supplements and appendices were not read.

## 2. The sources

### Offers of a workplace wellness programme (the Illinois lever)

| Source | Kind of study | Mark | What it gives |
|---|---|---|---|
| Song and Baicker (2019) | Randomised by worksite: 160 worksites of one U.S. warehouse retail company; 20 received a programme of 8 modules run by dietitians, 140 did not. Results after 18 months compare worksites with the programme and worksites without it, whether or not a person took part in the programme. Blood pressure and survey answers exist only for the 34% to 45% of employees who came to the screening or answered the survey | read: abstract; in the page text, table 4 and the rows of tables 2 and 3 used here, with the tables' notes | Differences in blood pressure, hypertension, smoking, medical spending and use of care, each with a 95% range (section 3) |
| Song and Baicker (2021) | The same trial after 3 years: 25 worksites with the programme, 135 without | read: abstract; in the author manuscript, the four exhibits with their notes and the paragraphs a search of the text brought up | The same kinds of differences after 3 years (section 3) |
| Peñalvo and others (2021) | Pooled analysis of 121 studies of workplace wellness programmes with several parts, 1990 to June 2020; 82 randomised, 39 not | read: abstract | Pooled change in systolic blood pressure: −2.03 mm Hg (95% range −3.16 to −0.89). It is pooled over the participants of each study (median 413 per study); the abstract does not say how many of the people offered a programme took part. The studies differed strongly from one another (the abstract gives heterogeneity of 46.9% to 91.5% across its outcomes) |
| Baicker, Cutler and Song (2010) | Pooled analysis of published studies of costs and savings | read: abstract | Medical costs fell by about $3.27 for every dollar spent on a programme. The abstract gives no range and does not say how many of the studies were randomised |
| Rongen and others (2013) | Pooled analysis of 18 randomised trials published before June 2012 | read: abstract | The overall effect on self-rated health, sickness absence, productivity and work ability was small (effect size 0.24, 95% range 0.14 to 0.34; the abstract does not define the unit of the effect size). Studies that analysed everyone as assigned found effects 2.6 times smaller; studies of poor quality found effects 2.9 times larger |
| Soler and others (2010) | Review of health-risk assessments with feedback at work, for a U.S. task force | read: abstract | The abstract gives no sizes. It judges the evidence strong or sufficient for nine outcomes when the assessment comes with health education, and insufficient for the assessment alone |
| Cahill and Lancaster (2014) | Cochrane review of 57 studies of help to stop smoking at work | read: abstract | Help aimed at single smokers raised quitting (individual counselling: odds ratio 1.96, 95% range 1.51 to 2.54). The authors found a lack of evidence that broad programmes aimed at several risks lower the share of smokers |
| Volpp and others (2009) | Randomised: 878 employees who smoked; information about programmes for quitting against the same information plus rewards of up to $750 | read: abstract | Quit 9 or 12 months after joining: 14.7% against 5.0%. After 15 or 18 months: 9.4% against 3.6% |
| Halpern and others (2015) | Randomised: 2,538 smokers (employees of one company, their relatives and friends); four reward programmes against usual care | read: abstract | Not smoking through 6 months: 9.4% to 16.0% in the four programmes against 6.0% with usual care |
| Baid, Hayles and Finkelstein (2021) | Review of the return on investment of U.S. workplace wellness programmes | read: abstract | **Left out.** Its conclusion rests on two studies that the abstract does not name. One of them may be the Illinois study, so the conclusion is not repeated here |

### Offers of health insurance (the Oregon lever)

| Source | Kind of study | Mark | What it gives |
|---|---|---|---|
| Brook and others (1983) | RAND Health Insurance Experiment: 3,958 people aged 14 to 61 were randomly given an insurance plan for 3 or 5 years; one plan made care free, the others made people pay a share | read: abstract | Among low-income people with high blood pressure, diastolic pressure was 3 mm Hg lower with free care. For the average participant no significant effect was found on eight other measures of health and habits |
| Keeler and others (1985) | The same experiment | read: abstract | Diastolic pressure was 0.8 mm Hg lower on average with free care; 1.9 mm Hg lower among people with hypertension; 3.5 mm Hg lower among low-income and 1.1 mm Hg lower among high-income people with hypertension |
| Keeler and others (1987) | The same experiment, 3,565 adults | read: abstract | Between the plans, no significant difference in nine health habits. People who paid a share fared worse on three kinds of cancer screening and better on weight, exercise and drinking |
| Lurie and others (1987) | The same experiment, insurance claims | read: abstract | Women on the free plan received more preventive care of several kinds. No cholesterol test is among the services the abstract names |
| Manning and others (1987) | The same experiment | read: abstract | A plan that covers only very large bills lowered spending on care by 31% compared with free care |
| King and others (2009) | Seguro Popular, Mexico: randomised inside 74 matched pairs of health-clinic areas; outcomes measured in 50 pairs (32,515 households) 10 months later. The treated areas were encouraged to enrol in public insurance and got upgraded clinics | read: abstract | For everyone in a treated area: the share of households with catastrophic health spending was 1.9 points lower (95% range 0.14 to 3.66), a fall of 23% from the starting share. The effect on health spending in poor households was 426 pesos (39 to 812); that sentence of the abstract gives no direction, and its other sentences describe reductions. No effect was found on spending on medicines, on health outcomes or on use of care |
| Michalopoulos and others (2012) | Accelerated Benefits Demonstration, U.S.: new disability-insurance beneficiaries without health insurance were randomly given health care benefits, benefits plus other support, or nothing | read: abstract | People given benefits used more care, had fewer unmet medical needs, spent less out of pocket and reported better health. The abstract gives no sizes; the report in the row below does |
| Weathers and Stegman (2012) | The same demonstration | read: abstract | Self-reported health was better one year after enrolment; no significant effect on deaths in the period observed. About 30% of the control group obtained insurance within a year |
| Weathers and others (2010) | The same demonstration, early findings | read: abstract | No sizes in the abstract |
| Michalopoulos and others (2011), the demonstration's twelve-month report, Volume 1 | The same demonstration. 1,997 new disability-insurance beneficiaries aged 18 to 54 without health insurance, in 53 metropolitan areas, were randomly put into a group given a health plan (AB), a group given the plan plus services by telephone (AB Plus), or a control group. The survey after 12 months that the tables use holds 274, 548 and 538 of them. Of those given the plan, 88.7% used it. About 40% of the control group had health coverage at some time in the year, and 34.9% at the interview | read: tables ES.1, 5.1, 5.2 and 5.3 and paragraphs found by a search of the text (PDF downloaded by the student) | Shares in the AB group, the AB Plus group and the control group, and the difference AB minus control. Any unmet medical need: 50.2%, 52.5%, 70.1%; −20.0 points. Did not get medical care: 30.3%, 26.9%, 53.9%; −23.6 points. Unmet medical need because of cost or lack of insurance: 28.6%, 24.3%, 59.9%; −31.3 points. Had a diagnostic test: 63.0%, 71.1%, 48.7%; +14.4 points. Out-of-pocket medical spending in the year, in three bands: under $1,000, 56.8%, 47.5%, 35.4% (+21.4 points); $1,000 to under $5,000, 28.8%, 39.2%, 37.6% (−8.9 points); $5,000 or more, 14.4%, 13.3%, 26.9% (−12.5 points). The report prints P values (0.000 for all of these except the middle band, 0.015) and no standard error. It gives no average amount of out-of-pocket spending, no share with any out-of-pocket spending, and no blood pressure |

## 3. What the sources give for each outcome

"Unit" says whether a number exists in the unit of the outcome, so that it can serve as a start value. Differences are the group with the offer minus the group without it, for everyone in the group, with 95% ranges in brackets.

| # | Outcome | Unit | What other trials found |
|---|---|---|---|
| 1 | Illinois systolic blood pressure | yes | Song and Baicker: +0.2 mm Hg (−1.7 to 2.2) after 18 months; −1.10 mm Hg (−2.75 to 0.55) after 3 years. Peñalvo and others, pooled, among participants: −2.03 mm Hg (−3.16 to −0.89) |
| 2 | Illinois high blood pressure (130/80) | near | Song and Baicker, hypertension by the cut-off 140/90: +2.7 points (−2.4 to 7.8) after 18 months |
| 3 | Illinois monthly spending | yes | Song and Baicker, medical spending per person per year: −$425.57 (−1,266 to 415) after 18 months; −$297.90 (−1,201 to 605) after 3 years. Divided by 12: −$35.46 and −$24.83 a month. Baicker, Cutler and Song: $3.27 per dollar spent, which gives −$41.42 a month with the programme cost of the Illinois study (the AI's arithmetic of folder 23) |
| 4 | Illinois any spending | no | Nothing found |
| 5 | Illinois any primary-care visit | near | Song and Baicker, any physician visit in the last 12 months, answered in a survey: −0.6 points (−5.3 to 4.1) after 18 months. From claims they report visits per year, not a share: +0.11 physician visits (−0.2 to 0.4) |
| 6 | Illinois current smoker | yes | Song and Baicker: −6.9 points (−12.9 to −0.9) after 18 months, with 24.6% smokers in the control group; the paper's own correction for many outcomes gives P = .52. After 3 years: −1.61 points (−4.99 to 1.76), with 14.7% in the control group. Cahill and Lancaster: a lack of evidence that broad programmes lower the share of smokers. Rewards aimed at smokers, among smokers: Volpp and others, 14.7% against 5.0% quit after 9 or 12 months; Halpern and others, 9.4% to 16.0% against 6.0% not smoking through 6 months |
| 7 | Oregon systolic blood pressure | no | RAND experiment, **diastolic** pressure, free care against paying a share: 0.8 mm Hg lower on average, 1.9 mm Hg among people with hypertension. King and others: no effect on health outcomes after 10 months |
| 8 | Oregon high blood pressure (130/80) | no | Nothing found |
| 9 | Oregon out-of-pocket spending | no | Accelerated Benefits: the share who spent $5,000 or more out of pocket in the year was 12.5 points lower in the group given the health plan (14.4% against 26.9%), and the share who spent under $1,000 was 21.4 points higher. The report gives no average in dollars. King and others: an effect of 426 pesos on health spending in poor households |
| 10 | Oregon any out-of-pocket spending | no | Nothing found. The Accelerated Benefits report gives bands of spending and no share with any spending. (King and others measure catastrophic spending: 1.9 points lower) |
| 11 | Oregon got all needed care | near, after a conversion | Accelerated Benefits, group given the health plan against control group after 12 months: any unmet medical need 20.0 points lower (50.2% against 70.1%); did not get medical care 23.6 points lower (30.3% against 53.9%). These compare a group with a plan and a group of which about 40% had coverage. Turned into the effect of an offer that raises coverage by 23.84 points, as the lottery did among this outcome's persons: +7.95 and +9.38 points in the share without such a need (`start_values_from_other_trials.py`) |
| 12 | Oregon cholesterol checked | near, after a conversion | Accelerated Benefits: had a diagnostic test, 14.4 points higher in the group given the health plan (63.0% against 48.7%). That is any diagnostic test, not a cholesterol test. Turned into the effect of an offer that raises coverage by 24.05 points: +5.77 points. RAND experiment: more preventive care for women on the free plan; no cholesterol test named. Song and Baicker report a higher share of recommended tests received (+3.2 points, 0.0 to 6.4, after 18 months), but that is a wellness programme, not insurance |

## 4. What was not found, and what is not known

- **Oregon outcomes.** For outcomes 7 to 10 the AI found no usable number from another randomised insurance trial: no systolic blood pressure, no share with high blood pressure, no out-of-pocket spending in dollars, no share with any out-of-pocket spending. For outcomes 11 and 12 the Accelerated Benefits report gives shares with another definition, which become start values only after the conversion described in point 5 of section 5.
- **The RAND experiment compared free care with paying a share.** Everyone in it was insured. The Oregon lever is an offer of insurance to people most of whom had none.
- **Studies without random assignment were left out.** Several studies compare states or years around an expansion of public insurance. They are not trials, and the AI did not search for them.
- **Which studies the pooled analyses contain** was not read. Peñalvo and others searched up to June 2020, so the Illinois study may be among their 121 studies.
- **Trial data on this computer.** The project's split holds training copies of two other trials that no result uses: the RAND teaching extract (`rand_hie_extract`; spending and visits, no blood pressure) and Seguro Popular (`seguro_popular_mexico`). Start values could be calculated from them instead of being taken from papers. That was not ordered and not done.

## 5. Four cautions for anyone who uses a number above as a start value

1. **Another programme, other people, another time span.** The warehouse trial offered classes by dietitians to retail workers; the Illinois study offered screening, assessments and activities with rewards to university employees.
2. **The two Song and Baicker papers are one trial.** They are two looks at the same worksites, not two separate pieces of evidence.
3. **Offered or taking part.** Rows 1 to 6 of this project compare everyone offered with everyone not offered. The pooled blood-pressure number is pooled over the participants of each study.
4. **A published range covers chance only.** It does not cover the differences named in point 1. `start_values_from_other_trials.py` therefore shows each start value with two values of its uncertainty.
5. **The Accelerated Benefits numbers are not the effect of an offer.** One group was given a health plan; about 40% of the control group had coverage at some time in the year. The AI turned each difference into the effect of an offer by lottery: difference × (this project's gain in coverage, about 24 points) / 60. That assumes that everyone given the plan was covered, that the trial changed the outcome only through coverage, and that a person who gains coverage is changed as much in Oregon as there. The people differ: new disability-insurance beneficiaries, of whom 70.1% of the control group had an unmet medical need, against low-income adults in Oregon, of whom 38.9% of the control group did not get all needed care on the training copy. A second variant therefore scales by that ratio. The report prints no standard error; the AI calculated one from the shares and the group sizes.

## 6. References

Baicker, K., Cutler, D., & Song, Z. (2010). Workplace wellness programs can generate savings. *Health Affairs, 29*(2), 304–311. https://doi.org/10.1377/hlthaff.2009.0626 (PMID 20075081)

Baid, D., Hayles, E., & Finkelstein, E. A. (2021). Return on investment of workplace wellness programs for chronic disease prevention: A systematic review. *American Journal of Preventive Medicine, 61*(2), 256–266. https://doi.org/10.1016/j.amepre.2021.02.002 (PMID 33965267)

Brook, R. H., Ware, J. E., Jr., Rogers, W. H., Keeler, E. B., Davies, A. R., Donald, C. A., Goldberg, G. A., Lohr, K. N., Masthay, P. C., & Newhouse, J. P. (1983). Does free care improve adults' health? Results from a randomized controlled trial. *The New England Journal of Medicine, 309*(23), 1426–1434. https://doi.org/10.1056/NEJM198312083092305 (PMID 6355851)

Cahill, K., & Lancaster, T. (2014). Workplace interventions for smoking cessation. *Cochrane Database of Systematic Reviews, 2014*(2), Article CD003440. https://doi.org/10.1002/14651858.CD003440.pub4 (PMID 24570145)

Halpern, S. D., French, B., Small, D. S., Saulsgiver, K., Harhay, M. O., Audrain-McGovern, J., Loewenstein, G., Brennan, T. A., Asch, D. A., & Volpp, K. G. (2015). Randomized trial of four financial-incentive programs for smoking cessation. *The New England Journal of Medicine, 372*(22), 2108–2117. https://doi.org/10.1056/NEJMoa1414293 (PMID 25970009)

Keeler, E. B., Brook, R. H., Goldberg, G. A., Kamberg, C. J., & Newhouse, J. P. (1985). How free care reduced hypertension in the health insurance experiment. *JAMA, 254*(14), 1926–1931. (PMID 4046121)

Keeler, E. B., Sloss, E. M., Brook, R. H., Operskalski, B. H., Goldberg, G. A., & Newhouse, J. P. (1987). Effects of cost sharing on physiological health, health practices, and worry. *Health Services Research, 22*(3), 279–306. (PMID 3119520)

King, G., Gakidou, E., Imai, K., Lakin, J., Moore, R. T., Nall, C., Ravishankar, N., Vargas, M., Téllez-Rojo, M. M., Hernández Ávila, J. E., Hernández Ávila, M., & Hernández Llamas, H. (2009). Public policy for the poor? A randomised assessment of the Mexican universal health insurance programme. *The Lancet, 373*(9673), 1447–1454. https://doi.org/10.1016/S0140-6736(09)60239-7 (PMID 19359034)

Lurie, N., Manning, W. G., Peterson, C., Goldberg, G. A., Phelps, C. A., & Lillard, L. (1987). Preventive care: Do we practice what we preach? *American Journal of Public Health, 77*(7), 801–804. https://doi.org/10.2105/ajph.77.7.801 (PMID 3592032)

Manning, W. G., Newhouse, J. P., Duan, N., Keeler, E. B., Leibowitz, A., & Marquis, M. S. (1987). Health insurance and the demand for medical care: Evidence from a randomized experiment. *The American Economic Review, 77*(3), 251–277. (PMID 10284091)

Michalopoulos, C., Wittenburg, D., Israel, D. A., & Warren, A. (2012). The effects of health care benefits on health care use and health: A randomized trial for disability insurance beneficiaries. *Medical Care, 50*(9), 764–771. https://doi.org/10.1097/MLR.0b013e31825a8bfc (PMID 22643198)

Michalopoulos, C., Wittenburg, D., Israel, D. A. R., Schore, J., Warren, A., Zutshi, A., Freedman, S., & Schwartz, L. (2011). *The Accelerated Benefits Demonstration and Evaluation Project: Impacts on health and employment at twelve months* (Vol. 1). MDRC. https://www.mdrc.org/sites/default/files/full_528.pdf (publisher's page: https://www.mdrc.org/work/publications/accelerated-benefits-demonstration-and-evaluation-project; downloaded by the student on 2026-11-21)

Peñalvo, J. L., Sagastume, D., Mertens, E., Uzhova, I., Smith, J., Wu, J. H. Y., Bishop, E., Onopa, J., Shi, P., Micha, R., & Mozaffarian, D. (2021). Effectiveness of workplace wellness programmes for dietary habits, overweight, and cardiometabolic health: A systematic review and meta-analysis. *The Lancet Public Health, 6*(9), e648–e660. https://doi.org/10.1016/S2468-2667(21)00140-7 (PMID 34454642)

Rongen, A., Robroek, S. J. W., van Lenthe, F. J., & Burdorf, A. (2013). Workplace health promotion: A meta-analysis of effectiveness. *American Journal of Preventive Medicine, 44*(4), 406–415. https://doi.org/10.1016/j.amepre.2012.12.007 (PMID 23498108)

Soler, R. E., Leeks, K. D., Razi, S., Hopkins, D. P., Griffith, M., Aten, A., Chattopadhyay, S. K., Smith, S. C., Habarta, N., Goetzel, R. Z., Pronk, N. P., Richling, D. E., Bauer, D. R., Buchanan, L. R., Florence, C. S., Koonin, L., MacLean, D., Rosenthal, A., Matson Koffman, D., . . . Task Force on Community Preventive Services. (2010). A systematic review of selected interventions for worksite health promotion: The assessment of health risks with feedback. *American Journal of Preventive Medicine, 38*(2, Suppl.), S237–S262. https://doi.org/10.1016/j.amepre.2009.10.030 (PMID 20117610)

Song, Z., & Baicker, K. (2019). Effect of a workplace wellness program on employee health and economic outcomes: A randomized clinical trial. *JAMA, 321*(15), 1491–1501. https://doi.org/10.1001/jama.2019.3307 (PMID 30990549; full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC6484807/)

Song, Z., & Baicker, K. (2021). Health and economic outcomes up to three years after a workplace wellness program: A randomized controlled trial. *Health Affairs, 40*(6), 951–960. https://doi.org/10.1377/hlthaff.2020.01808 (PMID 34097526; author manuscript: PubMed Central PMC8425177)

Volpp, K. G., Troxel, A. B., Pauly, M. V., Glick, H. A., Puig, A., Asch, D. A., Galvin, R., Zhu, J., Wan, F., DeGuzman, J., Corbett, E., Weiner, J., & Audrain-McGovern, J. (2009). A randomized, controlled trial of financial incentives for smoking cessation. *The New England Journal of Medicine, 360*(7), 699–709. https://doi.org/10.1056/NEJMsa0806819 (PMID 19213683)

Weathers, R. R., II, Silanskis, C., Stegman, M., Jones, J., & Kalasunas, S. (2010). Expanding access to health care for Social Security Disability Insurance beneficiaries: Early findings from the Accelerated Benefits demonstration. *Social Security Bulletin, 70*(4), 25–47. (PMID 21261168)

Weathers, R. R., II, & Stegman, M. (2012). The effect of expanding access to health insurance on the health and mortality of Social Security Disability Insurance beneficiaries. *Journal of Health Economics, 31*(6), 863–875. https://doi.org/10.1016/j.jhealeco.2012.08.004 (PMID 23000873)

## 7. The search terms

PubMed, 2026-11-21, sorted by relevance, six hits shown per term. `[Author]` and `[dp]` are PubMed's field tags.

```
Song Z[Author] AND Baicker K[Author] AND workplace wellness
Baicker K[Author] AND Cutler D[Author] AND Song Z[Author] AND wellness
Soler RE[Author] AND assessment of health risks with feedback
Brook RH[Author] AND free care AND adults health AND randomized
Keeler EB[Author] AND free care AND hypertension
King G[Author] AND Seguro Popular
Michalopoulos C[Author] AND health care benefits AND disability
Weathers RR[Author] AND health insurance AND disability
workplace wellness programmes dietary habits overweight cardiometabolic health systematic review meta-analysis Lancet Public Health
Volpp KG[Author] AND financial incentives AND smoking cessation AND randomized AND 2009[dp]
Lurie N[Author] AND preventive care AND insurance experiment
Manning WG[Author] AND health insurance AND demand for medical care AND randomized experiment
Malani A[Author] AND health insurance AND India AND randomized                (no hit)
Levine D[Author] AND health insurance AND Cambodia                            (no hit)
Cahill K[Author] AND workplace interventions for smoking cessation
Halpern SD[Author] AND smoking cessation AND reward AND deposit AND randomized
Rongen A[Author] AND workplace health promotion AND meta-analysis
Baid D[Author] AND return on investment AND workplace wellness
Sommers BD[Author] AND Baicker K[Author] AND health insurance coverage and health   (hits not opened: reviews that include the Oregon study)
Goldin J[Author] AND health insurance AND mortality                           (no hit)
randomized trial health insurance uninsured adults unmet need out-of-pocket intention-to-treat   (no hit)
```

Web search, 2026-11-21: `Accelerated Benefits Demonstration "Impacts on Health and Employment at Twelve Months" MDRC unmet medical needs out-of-pocket percent`.
