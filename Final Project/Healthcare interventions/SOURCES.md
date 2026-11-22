# Sources

List every dataset and outside source here: its name, where you got it (a
link), and its license. Your agent should add to this as you go.

State of 2026-11-22: written on 2026-11-19, with a note on data left out added on 2026-11-20 and outside sources on other trials added on 2026-11-21 and 2026-11-22. This file covers the healthcare variant of the project.
Full details of every download (file sizes, hashes, who downloaded what and
when) are in `Data downloads/Download manifest.md`. This file lies in the folder
`Healthcare interventions` since entry 120; paths are written from there.
Which columns of the data are used, how every number is calculated, and how
another person can repeat the work from their own download, is in
`Comparison of Aggregate Health Metrics/Methods and replication guide.md`
(moved there on 2026-11-21).

## Data used in the analysis

| Data | Where it came from | License |
| --- | --- | --- |
| Illinois Workplace Wellness Study, public use data (six files; 4,834 research subjects) | GitHub repository of J. Reif: https://github.com/reifjulian/illinois-wellness-data (commit `d94e43c`; its full name is `d94e43c3df1d1a40355a8c1834a6558e7829210f` according to GitHub's record, read through a fetch tool on 2026-11-19); study by D. Jones, D. Molitor and J. Reif | CC0 1.0, plus the repository's terms of use, accepted by the student on 2026-11-19: no investigation of specific research subjects; report any identity discovered by accident; cite Jones, Molitor and Reif (2019) |
| Oregon Health Insurance Experiment, public use files (nine data files, with guides and codebooks) | National Bureau of Economic Research: https://www.nber.org/research/data/oregon-health-insurance-experiment-data | NBER terms, accepted by the student: no identifying or contacting subjects, no commercial use, cite the data |

Under the terms above, only numbers computed over groups of people
(averages, shares, counts of groups) may go into the writeup.

Not every row of these data is used. In the Oregon data, households with
three names on the lottery list are left out of the analysis by the
student's decision (2026-11-20), and a row is unused where a value it needs
is missing. What is left out, why, and how many households and rows it
concerns is in
`Comparison of Aggregate Health Metrics/Data left out of the analysis.md`. No data file was changed.

## Example data of the starter bundle (not part of the project)

The project is a PDF writeup, not a website (the student's decision of
2026-11-19, entry 114). The row below came with the course's starter bundle.

| Data | Where it came from | License |
| --- | --- | --- |
| app/flips.json | Made up for the example. Delete it when you replace the example. | none |

## Data downloaded and split, but not used in the analysis

Seven further datasets were downloaded while choosing the question (entries
1 to 54 of `AI use and decision record.md`). The student chose the two above
(entries 54 and 95). The seven are listed, with their addresses and terms, in
the download manifest: Chamie 2021 (Uganda), NHANES 2017-2018, I2Q, CARES
(Philippines), RAND Health Insurance Experiment teaching extract, Kenya
malaria subsidy, and Seguro Popular (Mexico; no licence stated, left out of
all work).

## Outside sources

| Source | Used for | Where |
| --- | --- | --- |
| Jones, D., Molitor, D., & Reif, J. (2019). What do workplace wellness programs do? Evidence from the Illinois Workplace Wellness Study. *The Quarterly Journal of Economics, 134*(4), 1747–1791. | Description of the Illinois programme and of how its data were collected (sections II and III; the results tables were not read) | https://doi.org/10.1093/qje/qjz023 |
| Oregon Health Insurance Experiment guides and codebooks, shipped with the public use files | Meaning of columns; the rule to account for household size, households and survey weights | Same address as the data |
| Law, M. R., Wald, N. J., Morris, J. K., & Jordan, R. E. (2003). Value of low dose combination treatment with blood pressure lowering drugs. *BMJ, 326*(7404), 1427. | One comparison figure in the AI's review of the student's first guesses (about 9 mm Hg per drug at standard dose) | PubMed record 12829555: https://pubmed.ncbi.nlm.nih.gov/12829555/ |
| American Statistical Association. (2016, March 7). *American Statistical Association releases statement on statistical significance and p-values* [Press release]. | The six principles of the statement on p-values, for the AI's answer on the student's baseline (decision record, entry 151). Read by the AI as text extracted from the PDF. The statement itself (Wasserstein & Lazar, 2016, *The American Statistician, 70*(2), 129–133) refused automated reading and was not read | https://www.amstat.org/asa/files/pdfs/p-valuestatement.pdf |
| scikit-learn developers. (n.d.). *Metrics and scoring: Quantifying the quality of predictions*, section "Dummy estimators" (scikit-learn 1.9.1 documentation). Retrieved 2026-11-21. | Simple rules as baselines for a model, for the AI's list of baselines (entry 151). Wording returned by a helper AI tool; the AI did not see the page | https://scikit-learn.org/stable/modules/model_evaluation.html#dummy-estimators |
| WWRP/WGNE Joint Working Group on Forecast Verification Research. (n.d.). *Forecast verification: Methods, issues and FAQ*. Retrieved 2026-11-21. | Skill as accuracy relative to a reference forecast (random chance, persistence, climatology), for the AI's list of baselines (entry 151). Wording returned by a helper AI tool; the AI did not see the page | https://jwgfvr.github.io/forecastverification (https://www.cawcr.gov.au/projects/verification/ redirects there) |
| Wikipedia contributors. (n.d.). Conjugate prior. In *Wikipedia*. Retrieved 2026-11-21. | The row "Normal with known variance" of its table, for the formula of the weighted guess in the AI's list (entry 151). Returned by a helper AI tool with the fraction bars lost; the AI's reading was checked with simulated numbers | https://en.wikipedia.org/wiki/Conjugate_prior |
| Song, Z., & Baicker, K. (2019). Effect of a workplace wellness program on employee health and economic outcomes: A randomized clinical trial. *JAMA, 321*(15), 1491–1501. | Differences after 18 months in another randomised trial of a workplace wellness programme, for start values and context of the student's second round of guesses (decision record, entry 153). Read by the AI: the PubMed abstract and, in the text of the PubMed Central page, table 4 and the rows of tables 2 and 3 that are used, with the tables' notes | https://doi.org/10.1001/jama.2019.3307 (full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC6484807/) |
| Song, Z., & Baicker, K. (2021). Health and economic outcomes up to three years after a workplace wellness program: A randomized controlled trial. *Health Affairs, 40*(6), 951–960. | The same trial after 3 years, for start values and context of the student's second round of guesses (decision record, entry 153). Read by the AI: the PubMed abstract and, in the author manuscript on PubMed Central (PMC8425177), the four exhibits with their notes and the paragraphs that a search of the text brought up, not every paragraph | https://doi.org/10.1377/hlthaff.2020.01808 |
| Peñalvo, J. L., Sagastume, D., Mertens, E., Uzhova, I., Smith, J., Wu, J. H. Y., Bishop, E., Onopa, J., Shi, P., Micha, R., & Mozaffarian, D. (2021). Effectiveness of workplace wellness programmes for dietary habits, overweight, and cardiometabolic health: A systematic review and meta-analysis. *The Lancet Public Health, 6*(9), e648–e660. | Pooled change in systolic blood pressure in 121 studies, for start values and context of the student's second round of guesses (decision record, entry 153). Read by the AI: the PubMed abstract | https://doi.org/10.1016/S2468-2667(21)00140-7 |
| Baicker, K., Cutler, D., & Song, Z. (2010). Workplace wellness programs can generate savings. *Health Affairs, 29*(2), 304–311. | Savings per dollar spent on wellness programmes, for start values and context of the student's second round of guesses (decision record, entry 153); first named in entry 125 as cited by Jones and others. Read by the AI: the PubMed abstract | https://doi.org/10.1377/hlthaff.2009.0626 |
| Rongen, A., Robroek, S. J. W., van Lenthe, F. J., & Burdorf, A. (2013). Workplace health promotion: A meta-analysis of effectiveness. *American Journal of Preventive Medicine, 44*(4), 406–415. | Size of the effects of workplace health promotion in 18 randomised trials (entry 153). Read by the AI: the PubMed abstract | https://doi.org/10.1016/j.amepre.2012.12.007 |
| Soler, R. E., Leeks, K. D., Razi, S., Hopkins, D. P., Griffith, M., Aten, A., Chattopadhyay, S. K., Smith, S. C., Habarta, N., Goetzel, R. Z., Pronk, N. P., Richling, D. E., Bauer, D. R., Buchanan, L. R., Florence, C. S., Koonin, L., MacLean, D., Rosenthal, A., Matson Koffman, D., . . . Task Force on Community Preventive Services. (2010). A systematic review of selected interventions for worksite health promotion: The assessment of health risks with feedback. *American Journal of Preventive Medicine, 38*(2, Suppl.), S237–S262. | Review of health-risk assessments with feedback at work (entry 153); the abstract gives no sizes. Read by the AI: the PubMed abstract | https://doi.org/10.1016/j.amepre.2009.10.030 |
| Cahill, K., & Lancaster, T. (2014). Workplace interventions for smoking cessation. *Cochrane Database of Systematic Reviews, 2014*(2), Article CD003440. | What help to stop smoking at work changes (entry 153). Read by the AI: the PubMed abstract | https://doi.org/10.1002/14651858.CD003440.pub4 |
| Volpp, K. G., Troxel, A. B., Pauly, M. V., Glick, H. A., Puig, A., Asch, D. A., Galvin, R., Zhu, J., Wan, F., DeGuzman, J., Corbett, E., Weiner, J., & Audrain-McGovern, J. (2009). A randomized, controlled trial of financial incentives for smoking cessation. *The New England Journal of Medicine, 360*(7), 699–709. | Rewards for quitting among employees who smoke (entry 153). Read by the AI: the PubMed abstract | https://doi.org/10.1056/NEJMsa0806819 |
| Halpern, S. D., French, B., Small, D. S., Saulsgiver, K., Harhay, M. O., Audrain-McGovern, J., Loewenstein, G., Brennan, T. A., Asch, D. A., & Volpp, K. G. (2015). Randomized trial of four financial-incentive programs for smoking cessation. *The New England Journal of Medicine, 372*(22), 2108–2117. | Reward programmes for quitting among smokers (entry 153). Read by the AI: the PubMed abstract | https://doi.org/10.1056/NEJMoa1414293 |
| Baid, D., Hayles, E., & Finkelstein, E. A. (2021). Return on investment of workplace wellness programs for chronic disease prevention: A systematic review. *American Journal of Preventive Medicine, 61*(2), 256–266. | Read by the AI (PubMed abstract) and not used: its conclusion rests on two unnamed studies, of which one may be the Illinois study (entry 153) | https://doi.org/10.1016/j.amepre.2021.02.002 |
| Brook, R. H., Ware, J. E., Jr., Rogers, W. H., Keeler, E. B., Davies, A. R., Donald, C. A., Goldberg, G. A., Lohr, K. N., Masthay, P. C., & Newhouse, J. P. (1983). Does free care improve adults' health? Results from a randomized controlled trial. *The New England Journal of Medicine, 309*(23), 1426–1434. | RAND Health Insurance Experiment: what free care changed in health (entry 153). Read by the AI: the PubMed abstract | https://doi.org/10.1056/NEJM198312083092305 |
| Keeler, E. B., Brook, R. H., Goldberg, G. A., Kamberg, C. J., & Newhouse, J. P. (1985). How free care reduced hypertension in the health insurance experiment. *JAMA, 254*(14), 1926–1931. | RAND Health Insurance Experiment: diastolic blood pressure with free care and with paying a share (entry 153). Read by the AI: the PubMed abstract | PubMed record 4046121: https://pubmed.ncbi.nlm.nih.gov/4046121/ |
| Keeler, E. B., Sloss, E. M., Brook, R. H., Operskalski, B. H., Goldberg, G. A., & Newhouse, J. P. (1987). Effects of cost sharing on physiological health, health practices, and worry. *Health Services Research, 22*(3), 279–306. | RAND Health Insurance Experiment: health habits and screening by plan (entry 153). Read by the AI: the PubMed abstract | PubMed record 3119520: https://pubmed.ncbi.nlm.nih.gov/3119520/ |
| Lurie, N., Manning, W. G., Peterson, C., Goldberg, G. A., Phelps, C. A., & Lillard, L. (1987). Preventive care: Do we practice what we preach? *American Journal of Public Health, 77*(7), 801–804. | RAND Health Insurance Experiment: preventive care by plan (entry 153). Read by the AI: the PubMed abstract | https://doi.org/10.2105/ajph.77.7.801 |
| Manning, W. G., Newhouse, J. P., Duan, N., Keeler, E. B., Leibowitz, A., & Marquis, M. S. (1987). Health insurance and the demand for medical care: Evidence from a randomized experiment. *The American Economic Review, 77*(3), 251–277. | RAND Health Insurance Experiment: spending by plan (entry 153). Read by the AI: the PubMed abstract | PubMed record 10284091: https://pubmed.ncbi.nlm.nih.gov/10284091/ |
| King, G., Gakidou, E., Imai, K., Lakin, J., Moore, R. T., Nall, C., Ravishankar, N., Vargas, M., Téllez-Rojo, M. M., Hernández Ávila, J. E., Hernández Ávila, M., & Hernández Llamas, H. (2009). Public policy for the poor? A randomised assessment of the Mexican universal health insurance programme. *The Lancet, 373*(9673), 1447–1454. | Randomised trial of an insurance programme in Mexico (entry 153); first named in entry 125 as cited by the Oregon analysis plan. Read by the AI: the PubMed abstract | https://doi.org/10.1016/S0140-6736(09)60239-7 |
| Michalopoulos, C., Wittenburg, D., Israel, D. A., & Warren, A. (2012). The effects of health care benefits on health care use and health: A randomized trial for disability insurance beneficiaries. *Medical Care, 50*(9), 764–771. | Accelerated Benefits Demonstration: directions of the effects of health care benefits (entry 153). Read by the AI: the PubMed abstract, which gives no sizes. The sizes are in the demonstration's twelve-month report, the next row but two | https://doi.org/10.1097/MLR.0b013e31825a8bfc |
| Weathers, R. R., II, & Stegman, M. (2012). The effect of expanding access to health insurance on the health and mortality of Social Security Disability Insurance beneficiaries. *Journal of Health Economics, 31*(6), 863–875. | The same demonstration: self-reported health and deaths (entry 153). Read by the AI: the PubMed abstract | https://doi.org/10.1016/j.jhealeco.2012.08.004 |
| Weathers, R. R., II, Silanskis, C., Stegman, M., Jones, J., & Kalasunas, S. (2010). Expanding access to health care for Social Security Disability Insurance beneficiaries: Early findings from the Accelerated Benefits demonstration. *Social Security Bulletin, 70*(4), 25–47. | The same demonstration, early findings (entry 153); the abstract gives no sizes. Read by the AI: the PubMed abstract | PubMed record 21261168: https://pubmed.ncbi.nlm.nih.gov/21261168/ |
| Michalopoulos, C., Wittenburg, D., Israel, D. A. R., Schore, J., Warren, A., Zutshi, A., Freedman, S., & Schwartz, L. (2011). *The Accelerated Benefits Demonstration and Evaluation Project: Impacts on health and employment at twelve months* (Vol. 1). MDRC. | The sizes of that demonstration's effects on unmet medical needs, diagnostic tests and out-of-pocket spending, for start values of the Oregon outcomes 11 and 12 (decision record, entries 154 and 155). Downloaded by the student on 2026-11-21 and saved as `Data downloads/The Accelerated Benefits Demonstration and Evaluation Project .pdf` (822,050 bytes; SHA-256 `50a5eba182c3e935052397ab88f84c4765ab48c4983aabdec333b9e8c7a58ee8`); it is not entered in the download manifest. Read by the AI: tables ES.1, 5.1, 5.2 and 5.3 and the paragraphs that a search of the text brought up, not every page. Volume 2 was not read | https://www.mdrc.org/sites/default/files/full_528.pdf (publisher's page: https://www.mdrc.org/work/publications/accelerated-benefits-demonstration-and-evaluation-project) |

The 20 rows on other trials, from Song and Baicker (2019) to Michalopoulos and others (2011), were added on 2026-11-21 and 2026-11-22 (decision record, entries 153 and 155). What each source says, how the search was made and what was not found is written in `Baselines and guess methods/3 Earlier trials/Earlier trials.md`. That folder is untracked by the student's order of entry 152, so it is on the student's computer and not in the repository.
