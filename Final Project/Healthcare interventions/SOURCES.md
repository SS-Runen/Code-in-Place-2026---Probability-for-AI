# Sources

List every dataset and outside source here: its name, where you got it (a
link), and its license. Your agent should add to this as you go.

State of 2026-11-19, with a note on data left out added on 2026-11-20. This file covers the healthcare variant of the project.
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
