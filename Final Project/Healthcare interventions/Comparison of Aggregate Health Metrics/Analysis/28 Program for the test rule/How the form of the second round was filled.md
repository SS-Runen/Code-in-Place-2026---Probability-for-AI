# How the form of the second round of guesses was filled

Final project, Probability for AI, healthcare variant. Written by the AI (Claude) on 2026-11-22 (decision record, entries 161 and 162; the student's confirmation of the spread, entry 165, was added the same day). The decision is the student's. The AI wrote the numbers into the form at the student's instruction and names below where each number comes from.

**The form** is `second_round_guesses.csv` in this folder. It was filled on 2026-11-22 at 10:44, before any test set was opened: at that time the log of test-set openings held its heading and no opening.

## 1. The student's instruction

The AI asked before the opening what should happen with the empty form (decision record, entry 160, point 7). The student's answer, word for word (entry 161):

> "Fill in the form  for me using the conclusions that can be drawn from my proposed baseline. I intended the baseline to serve as my second guess, so any entry that cannot be filled in should be marked as an entry my baseline did not cover or fulfil."

## 2. The student's baseline

Described by the student on 2026-11-21 (entry 150), word for word:

> "Assume the null hypothesis is true as a starting assumption: there is no difference between the true aggregate health metrics of the control group and the experimental group. Evaluate each aggregate metric individually. I assume that the variance around the true mean of the aggregate health metrics is normally distributed. Under that assumption, I can quantify the probability of getting the aggregate values of the experimental group by chance if the null hypothesis were true."

## 3. What the form asks for, and what was written

The form asks, for each of the twelve outcomes, for a centre and a spread: the student's normal curve for the difference that the test copy will show, lever group minus control group.

| Entry | What was written | Where it comes from |
|---|---|---|
| Centre, all twelve outcomes | 0 | The baseline's first sentence: no difference between the two groups. |
| Shape | a normal curve | The baseline's own assumption. A centre and a spread mean a normal curve in this form. |
| Spread, each outcome | 2 × s, with s the standard error of the training difference | **The baseline's words name no number for the spread.** The number is the size of chance alone for a test copy: s as measured on the training copy by the redraws the student kept in entry 130, times 2 because a test copy holds a quarter as many units (part 6 of the accepted rule). The AI had written the student's baseline into the form in this way in entry 151 and in the record's section on the form ("centre 0 and the spread by chance alone"), and calculated it as "baseline 1" in entries 153 and 158. **The student confirmed this spread on 2026-11-22 at 12:27 ("Yes, it stands", entry 165).** That confirmation came after the test sets had been opened (10:51) and after the student had been shown the results; the number itself was written into the form before the opening and was not changed. |

**No entry had to be marked as not covered.** The baseline gives a centre for every outcome and, with the two things named in the last line of the table, a spread for every outcome.

The filled form is equal, byte for byte, to the sheet `Baselines and guess methods/6 Baselines on the training copies/guess sheets/baseline 1 no effect.csv`, which was recorded at 07:55 on the same day, before the student's instruction. SHA-256 of both: `5389f80d65bdfbc5162d1af83f28e39ebd4fb0ea1a32e201f99e9f167c792926`.

**What this means for the score.** The student's curve is the same curve as the story "no effect" of the accepted rule, for every outcome. So the program will print a gap of 0 between the student's curve and "no effect", and between the student's curve and "effect" the gap of the rule with the sign turned.

## 4. What the baseline does not cover

None of these is an entry of the form.

- **The direction or size of an effect.** The baseline says there is none.
- **A number for the spread.** See section 3.
- **The outcomes taken together.** The baseline takes each outcome by itself.

## 5. Where the training copy speaks against the baseline's starting assumption

The baseline's own conclusion on the training copies is the chance, if there is no effect, of a difference at least as far from zero as the one found (`Analysis/25 Check of the description of the method/`, part 4; calculated again in `Baselines and guess methods/6 Baselines on the training copies/`). The student's line at 5% for a training copy's own difference is 1.959964 × s (entry 134).

Three outcomes lie beyond that line on the training copy: 10, 11 and 12. For them the baseline still gives a guess, "no effect", and it was written into the form as for the other nine. They are marked here, in the last column, because the form itself can hold numbers only. Whether the mark changes anything is the student's to decide.

| # | Outcome | Centre written | Spread written | Training difference d | d in standard errors | Chance of it if there is no effect | Beyond the 5% line for a training difference |
|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure, mm Hg | 0 | 1.586044 | −0.915 | −1.15 | 24.845% | no |
| 2 | Illinois high blood pressure, points | 0 | 5.406870 | −0.270 | −0.10 | 92.037% | no |
| 3 | Illinois monthly spending, dollars a month | 0 | 95.258220 | +21.197 | +0.45 | 65.628% | no |
| 4 | Illinois any spending, points | 0 | 2.253968 | −0.465 | −0.41 | 68.009% | no |
| 5 | Illinois any primary-care visit, points | 0 | 3.781140 | +0.773 | +0.41 | 68.256% | no |
| 6 | Illinois current smoker, points | 0 | 1.070352 | −0.950 | −1.78 | 7.587% | no |
| 7 | Oregon systolic blood pressure, mm Hg | 0 | 0.748576 | +0.092 | +0.25 | 80.610% | no |
| 8 | Oregon high blood pressure, points | 0 | 2.281678 | −0.522 | −0.46 | 64.704% | no |
| 9 | Oregon out-of-pocket spending, dollars a year | 0 | 86.779842 | −68.787 | −1.59 | 11.289% | no |
| 10 | Oregon any out-of-pocket spending, points | 0 | 2.228590 | −3.728 | −3.35 | 0.082% | **yes** |
| 11 | Oregon got all needed care, points | 0 | 2.138296 | +3.417 | +3.20 | 0.139% | **yes** |
| 12 | Oregon cholesterol checked, points | 0 | 2.050674 | +4.088 | +3.99 | 0.007% | **yes** |

The chances are those of the normal curve around zero with spread s, from the saved output of folder 25, part 4.

## 6. How to check this file

- `python -I -B apply_test_rule.py` in this folder does not read the form (the rehearsal reads training copies only). `test_apply_test_rule.py`, test T6, shows that the pipeline's reader accepts a filled form and refuses a half-filled one.
- `Baselines and guess methods/6 Baselines on the training copies/baselines_on_training_copies.py`, check T8, compares the form with the sheet "baseline 1 no effect" line by line.
- The run on the test copies prints the SHA-256 of the form beside those of the two record files.
