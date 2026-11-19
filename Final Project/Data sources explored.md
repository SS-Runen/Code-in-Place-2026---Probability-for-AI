# Data sources explored

Final project, Probability for AI. Search done by the AI (Claude) on 2026-11-19 at the student's request.

> This file is the first, narrower search. The later wide search is in `Wide data search catalogue.md`, which supersedes this file where they differ. One correction from it: the Cochrane 2025 review included 48 studies and pooled 39 of them (18,303 participants) for its main result, risk ratio 1.52 (95% CI 1.33 to 1.74).

## Scope and limits of this file

- Nothing was downloaded. No data file was opened. Every statement below comes from a web page that was read, or from a search-result summary of a page.
- Where a page could not be read, or a fact comes from the AI's memory and not from a page, the text says so.
- No data here is invented or simulated.

## A correction to the starting premise

A measured chemical proves exposure, not cause. Cotinine (the nicotine marker) stays raised for only about 20 hours after exposure to tobacco smoke, so it measures recent exposure, not a lifetime of it ([Australian Bureau of Statistics, 2013](https://abs.gov.au/ausstats/abs@.nsf/Lookup/12A59D96A7020D6ACA257CBA001A4FCF?opendocument=)). The causal link comes from the study design: a randomised trial, or a cohort that is measured first and followed afterwards. The strongest sources below combine a laboratory measurement with one of those designs.

## The four starter sites

| Site | What it is | Result |
|---|---|---|
| CDC, Preventing Chronic Disease article | Area-level study of chronic disease prevalence by zip code area, built on modelled survey estimates (CDC PLACES, from BRFSS) | Read. No laboratory measurements. Cross-sectional and area-level ([Benavidez et al., 2024](https://www.cdc.gov/pcd/issues/2024/23_0267.htm)). |
| NCI CDAS, PLCO lung dataset | Cancer screening trial, about 155,000 participants, 13 years of follow-up | Read. Not an open download: a project must be approved and data transfer agreements completed. Data dictionaries are public ([National Cancer Institute, n.d.](https://cdas.cancer.gov/datasets/plco/21/)). |
| PSA Data Archive, NDHS catalog | Philippine National Demographic and Health Survey microdata | Page refused automated access (HTTP 403). Search results show survey years 1998, 2003, 2008, 2013, 2017 and 2022, with 2003 and 2013 marked as public use files ([Philippine Statistics Authority, n.d.-a](https://psada.psa.gov.ph/catalog/NDHS)). Not confirmed: the access tier of the other years; whether any laboratory measurements exist. |
| PSA OpenSTAT API documentation | Philippine official statistics tables | Page refused automated access (HTTP 403). Search results show tables of registered deaths by age group, sex, region and cause for 2023 and 2024, with CSV and API access under an open licence that asks for source attribution ([Philippine Statistics Authority, n.d.-b](https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__1A__VS__DE/?tablelist=true)). These are counts per region, not per person. The API request format was not confirmed. |

## Open sources with measured evidence

| Source | Region | What is measured | Design | Access |
|---|---|---|---|---|
| NHANES + public-use linked mortality files | U.S. | Laboratory tests per person, then death records | Cohort | Free download |
| CARES commitment-contract trial | Philippines | Urine test for nicotine and cotinine | Randomised | Replication data posted |
| Commitment-contract and team-incentive trial | Thailand | Biochemically verified quitting | Randomised | Counts published |
| Cochrane review of incentives for quitting | Many countries | Biochemically verified quitting | 48 randomised trials | Full text refused automated access |
| Oregon Health Insurance Experiment | U.S. | Blood pressure, cholesterol, blood sugar | Randomised (lottery) | Free download |
| Expanded National Nutrition Survey (ENNS), clinical component | Philippines | Blood pressure, fasting blood sugar | Survey | Free CSV according to search results |

### NHANES and the linked mortality files

- Public-use linked mortality files exist for the NHANES survey cycles 1999–2000 to 2017–2018 and for NHANES III ([National Center for Health Statistics, n.d.](https://www.cdc.gov/nchs/data-linkage/mortality-public.htm)).
- The files are in a public FTP folder, with read-in programs for R, SAS and Stata: <https://ftp.cdc.gov/pub/Health_Statistics/NCHS/datalinkage/linked_mortality/>. The file names end in `_MORT_2019_PUBLIC.dat`.
- In the public-use files, alive-or-dead status is unaltered. Cause of death and follow-up time are replaced with synthetic values for some records. Adults only.
- A published study joined serum cotinine from the 1999–2018 cycles to these files ([search result, PMC11873280](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11873280/)). That article was not opened.
- From the AI's memory, not confirmed in this search: the join key is the participant number (`SEQN`); NHANES laboratory files include liver enzymes (ALT, AST, GGT).

### CARES trial, Philippines

- Smokers were offered a savings account: they deposited their own money and got it back only if they passed a urine test for nicotine and cotinine. This matches the "punish" mechanism of the project idea.
- Search-result summaries report: 11 percent of smokers offered the contract took it up; those offered it were 3.4 to 5.7 percentage points more likely to pass the 12-month urine test than the control group; the 12-month tests were surprise tests.
- Replication data is posted by the American Economic Association ([Giné et al., 2010](https://www.aeaweb.org/aej/app/data/2009-0213_data.zip)), and a Harvard Dataverse record exists (doi:10.7910/DVN/28273).
- Not confirmed: the paper and the data files were not opened; the figures above come from search summaries only.

### Thailand trial

- Biochemically verified 7-day abstinence at 6 months: 58 of 131 (44.3%) with the commitment contract, team incentives and text reminders, against 13 of 69 (18.8%) with counselling alone ([White et al., 2013](https://pubmed.ncbi.nlm.nih.gov/24139765/)). Figures from the search-result summary of the PubMed record.
- A second, larger trial by the same group (SMILE, Bangkok worksites, 4,241 smokers) was found in search results only.

### Cochrane review of incentives for smoking cessation

- 2025 update: 48 mixed-population trials with about 21,900 participants; high-certainty evidence that incentives improve long-term quit rates; rewards were given only for biochemically verified abstinence ([Notley et al., 2025](https://www.cochranelibrary.com/cdsr/doi/10.1002/14651858.CD004307.pub7/full)).
- Secondary reports disagree on the count (47 or 48 trials; 14 or 15 new ones).
- Not confirmed: the pooled risk ratio at longest follow-up; whether quitters and totals are listed per trial and per arm. The full text returned HTTP 403.

### Oregon Health Insurance Experiment

- Health insurance (Medicaid) was given by lottery, which makes it a randomised test of a resource allocation.
- The public use data is a free download under usage terms: no identifying of subjects, no commercial use, cite the data ([National Bureau of Economic Research, n.d.](https://www.nber.org/research/data/oregon-health-insurance-experiment-data)).
- Not confirmed from the download page: the variable list. A secondary summary says the in-person measurements include blood pressure, cholesterol and glycated haemoglobin.

### ENNS clinical component, Philippines

- Covers smoking, drinking, physical activity and blood pressure in 116 provinces and highly urbanised cities, and fasting blood sugar in 96 ([Food and Nutrition Research Institute, n.d.](https://enutrition.fnri.dost.gov.ph/download.php?path=uploads%2F2018-19-21_Metadata_Documentation_CLINICAL.pdf&type=puf)). Survey years 2018, 2019 and 2021.
- Not confirmed: the download page returned a server error (HTTP 500), so the access conditions come from search results only.

## Useful but not open

| Source | Region | Why it is useful | Barrier |
|---|---|---|---|
| KNHANES linked to cause-of-death data ([Yun et al., 2022](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9117103/)) | South Korea | 69,855 people matched, 6,567 deaths | Application and review. Whether urinary cotinine is in the linked file was not confirmed. |
| Health Survey for England ([UK Data Service, n.d.](https://datacatalogue.ukdataservice.ac.uk/studies/study/9319)) | England | Saliva cotinine | Registration and an End User Licence. A 2011 teaching dataset also needs registration. |
| National Health Measures Survey ([Australian Bureau of Statistics, n.d.](https://www.abs.gov.au/statistics/microdata-tablebuilder/available-microdata-tablebuilder/national-health-measures-survey)) | Australia | Cotinine and other blood and urine tests | Detailed data only in a secure environment for approved users. |
| Lung Health Study ([National Heart, Lung, and Blood Institute, n.d.](https://biolincc.nhlbi.nih.gov/studies/LHS/)) | U.S. | Quit-smoking trial with 12 to 15 years of follow-up | Registration and a data request. Whether cotinine is in the released data was not confirmed. |
| PLCO lung dataset | U.S. | See the starter sites table | Project approval and data transfer agreements. |
| Cebu Longitudinal Health and Nutrition Survey | Philippines | Cohort with blood samples from the 2005 round | On a university Dataverse; some files are restricted. Found in search results only. |
| WHO alcohol-attributable deaths ([World Health Organization, n.d.](https://www.who.int/data/gho/data/indicators/indicator-details/GHO/alcohol-attributable-fractions-all-cause-deaths-(-))) | By country | Country comparisons | Open, but these are modelled estimates, not observations. |

## Data sets that intersect

- **A. NHANES laboratory files + linked mortality files.** Each person's measured cotinine or liver enzymes joined to whether they later died. Shows that measured exposure predicts death. Does not show that incentives work.
- **B. Philippine trial + Thai trial + Cochrane trials.** The same measured outcome (verified quitting) under the same kind of intervention in several countries. Randomised and laboratory-verified, and it includes the Philippines. The data is small: each trial gives a few counts.
- **C. OpenSTAT deaths by region + ENNS risk factors by province.** A Philippine picture at area level only. It cannot support a causal claim about individuals.

## Options for the student's decision (not yet decided)

- **Option B**, the AI's recommendation: the only one that tests rewards and punishments directly. The locked test set would be whole trials held back.
- **Option A**: large person-level data and an easy locked test set, but no claim about incentives.
- **Oregon experiment**: randomised and measured, but about insurance, not habits.
- **Option C**: Philippine and open, but weakest on cause.

## References

The author lists marked "et al." and the volume, page and article numbers for White et al. and Yun et al. come from the AI's memory or partial search results, not from the pages themselves. Check them before citing.

Australian Bureau of Statistics. (n.d.). *Microdata: National Health Measures Survey*. https://www.abs.gov.au/statistics/microdata-tablebuilder/available-microdata-tablebuilder/national-health-measures-survey

Australian Bureau of Statistics. (2013). *Australian Health Survey: Users' guide, 2011–13* (Cat. No. 4363.0.55.001). https://abs.gov.au/ausstats/abs@.nsf/Lookup/12A59D96A7020D6ACA257CBA001A4FCF?opendocument=

Benavidez, G. A., Zahnd, W. E., Hung, P., & Eberth, J. M. (2024). Chronic disease prevalence in the US: Sociodemographic and geographic variations by zip code tabulation area. *Preventing Chronic Disease, 21*, Article 230267. https://www.cdc.gov/pcd/issues/2024/23_0267.htm

Food and Nutrition Research Institute. (n.d.). *Philippines Expanded National Nutrition Survey: 2018, 2019, & 2021: Clinical and health survey metadata documentation*. Department of Science and Technology. https://enutrition.fnri.dost.gov.ph/download.php?path=uploads%2F2018-19-21_Metadata_Documentation_CLINICAL.pdf&type=puf

Giné, X., Karlan, D., & Zinman, J. (2010). *Replication data for: Put your money where your butt is: A commitment contract for smoking cessation* [Data set]. American Economic Association. https://www.aeaweb.org/aej/app/data/2009-0213_data.zip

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
