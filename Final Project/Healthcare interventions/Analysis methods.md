# Analysis methods of this project, and how they are kept apart

Final project, Probability for AI, healthcare variant. Written by the AI (Claude) on 2026-11-21 at the student's order (decision record, entry 146). The student decided that each analysis method gets its own folder and its own central script, so that a method neither affects another nor is affected by it. The AI proposed three folder layouts; the student chose the one described here. Brought up to date on 2026-11-22 at the student's order (entry 157): the folder for calculations that support the student's guesses, and rule 6. On the same day the file for reviewers and the state of the opening log were added (entries 170 and 171).

## 1. The methods

| Method | Folder | Central script | State |
|---|---|---|---|
| Comparison of Aggregate Health Metrics | `Comparison of Aggregate Health Metrics/` | `aggregate_comparison.py` in that folder | In use. Training results exist. The test sets of its two studies were opened on 2026-11-22 by the student's decision, and the results on the test copies exist (guide, section 11). |
| Per-person model with parameters fitted sample by sample | none yet | none yet | Planned by the student. Nothing exists. |
| Neural network | none yet | none yet | Planned by the student, without details so far. Nothing exists. |

## 2. What lies where

```
Healthcare interventions/
  README.md                            where a person who reviews or repeats the project begins (since 2026-11-22)
  AI use and decision record.md        for the whole project
  AI-NOTES.md, SOURCES.md              for the whole project
  Analysis methods.md                  this file
  requirements.txt                     the Python packages
  Wide data search catalogue.md        the search for datasets
  Data downloads/                      the downloaded original files; shared by all methods; never changed
  Baselines and guess methods/         calculations for the student's guesses; not a method and not part of
                                       any method's pipeline; untracked until 2026-11-22 (entry 152), committed at the student's order of entry 161
  Comparison of Aggregate Health Metrics/
    aggregate_comparison.py            the central script of this method
    Central script/                    its helper, its tests and its records
    Methods and replication guide.md   what was done and how to repeat it
    Data left out of the analysis.md   which data the results do not use
    Data pipeline/                     makes the training and test copies and checks them
    Data splits/                       the copies and their records
    Analysis/                          the analysis scripts, numbered 01 to 31, with their saved outputs
    Report on the analysis and its results.ipynb
                                       a report written by the AI at the student's order (entries 167 and 168);
                                       not tracked by git, by the student's order; not part of the pipeline
```

Until 2026-11-21 the folders `Analysis`, `Data pipeline` and `Data splits` and the two documents lay directly in `Healthcare interventions`. Entries of the decision record before entry 146 name them at that place. The files were moved without a change of content, except for five files of code in which the place of `Data downloads` is written (decision record, entry 147).

## 3. The rules of separation

1. **A method's folder holds everything that belongs to that method alone:** its code, its copies of the data, its records, its results and its documents.
2. **`Data downloads` is the only shared folder.** Every method only reads it. No method writes into it.
3. **A method's code uses no path into another method's folder** and imports nothing from it. A method that wants code of another method copies the file into its own folder and says so in its documents.
4. **Each method has one central script** in its own folder. It maps a request to that method's code and to nothing else.
5. **The project-wide documents stay at the top:** `README.md` (for reviewers, since 2026-11-22), the decision record, `AI-NOTES.md`, `SOURCES.md` and this file.
6. **Calculations that support a guess or a baseline are not a method.** They lie in a folder of their own beside the method folders (now `Baselines and guess methods/`). They may import a method's functions and read its saved results and its training copies. They change no file of a method's folder, no script of a method depends on them, and they are not listed in a method's replication check. The student's order (decision record, entry 152): "Calculate the baselines without affecting the analysis pipeline, e.g., import functions from the analysis pipeline if that is appropriate instead of modifying pipeline function outputs to serve both the baseline and end-to-end analysis." Rule 3 is about two methods; it does not forbid these imports.

How rule 3 is tested for the present method: the sandbox test of its central script puts a made-up folder of another method beside it, with files of the same names that would stop any program importing them, and the results come out the same (`Comparison of Aggregate Health Metrics/Central script/test_central_script_sandbox.py`, test C7).

## 4. One thing a new method must take care of: the locked test sets

This was pointed out by the AI and is not decided.

- **The test side belongs to the data, not to a method.** The present method put one fifth of the units (persons, or households in the Oregon study) on the test side, by a rule that reads no outcome (`Comparison of Aggregate Health Metrics/Data pipeline/README.md`).
- **A new method with its own data pipeline keeps the lock meaningful only if it puts the same units on the test side.** Otherwise units that one method has studied as training data are test data of the other.
- **A test set that was opened for one method is no longer unseen for a later method.** The opening log lies in `Comparison of Aggregate Health Metrics/Data splits/test_set_opening_log.csv`. On 2026-11-21 it held no opening. Since 2026-11-22, 10:51, it holds the openings of the test sets of the two studies of the present method (`illinois_wellness` and `oregon_health_insurance`; decision record, entries 159 and 163). For a later method these two test sets are no longer unseen; the test sets of the seven other datasets are locked.
