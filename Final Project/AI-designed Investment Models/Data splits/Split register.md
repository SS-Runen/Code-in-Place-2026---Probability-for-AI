# Split register

One line per split, added by `General tools/split_tool.py`. A line is never changed; a split that is made again gets a new line.

Since 2026-11-30 a line whose column Made holds a time followed by "units taken out" records that units were taken out of a split by the command take-out: no side was decided again, and the columns Units and On the test side count the units in force. The units taken out stand, with the side they had, in `units taken out.csv` in the folder of the split.

| Split | Made | Unit | Stratum | Share | Seed text | Units | On the test side | Table of units (SHA-256) | Decided by |
|---|---|---|---|---|---|---|---|---|---|
| master | 2026-11-25T18:55:48 | company_number | industry_division | 1/5 | 2026-11-25_six_forty_four | 21317 | 4264 | `companies.tsv` (d69a2abac429a6b5) | the student; decision record, entries 33, 126, 127, 143 and 153 |
| master | 2026-11-30T22:32:30: 165 units taken out of the split made 2026-11-25T18:55:48; no side was decided again | company_number | industry_division | 1/5 | 2026-11-25_six_forty_four | 21152 | 4235 | `units.csv` in force (be7e0986194aff1a) | the student; decision record, entries 459 and 461 |
| master | 2026-12-01T07:58:05: 128 units taken out of the split made 2026-11-25T18:55:48; no side was decided again | company_number | industry_division | 1/5 | 2026-11-25_six_forty_four | 21024 | 4205 | `units.csv` in force (97f3165bd374700c) | the student; decision record, entries 459, 461 and 465 |
