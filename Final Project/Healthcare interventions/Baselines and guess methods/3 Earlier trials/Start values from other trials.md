# Start values from other trials, and the curves they give (baseline 3)

Made by `start_values_from_other_trials.py` on 2026-11-21 from `earlier_trials.csv` (numbers the AI typed in from sources it read; see `Earlier trials.md`) and from the training differences d and standard errors s of the pipeline. No data copy was read. Nothing here is a result of the project, and no start value is chosen: that is the student's decision.

The Illinois outcomes 1, 2, 3, 5 and 6 and the Oregon outcomes 11 and 12 have lines. For outcomes 4 and 7 to 10 no usable number was found.

## 1. The start values

"Match": direct = same unit and an offer compared with no offer; near = another definition of the outcome; pooled = pooled over the participants of many studies; derived = the AI's arithmetic from a published ratio. "Distance" = (d − m) / √(se² + s²).

The lines of Michalopoulos et al. (2011) come from a trial that gave a health plan to one group, while about 40% of its control group had coverage at some time in the year. They are turned into the effect of an offer by lottery: published effect × (this project's gain in coverage, about 24 points) / 60. Their standard errors are the AI's arithmetic from the published shares and group sizes, because the report prints none. Both steps are gap-fills by the AI, explained at the top of the script.

| # | Outcome | Source | Time span | Match | Variant | Start value m | 95% range | Standard error | Training difference d | Distance |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure | Song and Baicker (2019) | 18 months | direct | as published | +0.200 | -1.700 to +2.200 | 0.995 | -0.915 | -0.88 |
| 1 | Illinois systolic blood pressure | Song and Baicker (2021) | 3 years | direct | as published | -1.100 | -2.750 to +0.550 | 0.842 | -0.915 | +0.16 |
| 1 | Illinois systolic blood pressure | Penalvo et al. (2021) | median 9 months | pooled | as published | -2.030 | -3.160 to -0.890 | 0.579 | -0.915 | +1.14 |
| 2 | Illinois high blood pressure | Song and Baicker (2019) | 18 months | near | as published | +2.700 | -2.400 to +7.800 | 2.602 | -0.270 | -0.79 |
| 3 | Illinois monthly spending | Song and Baicker (2019) | 18 months | direct | as published | -35.464 | -105.500 to +34.583 | 35.736 | +21.197 | +0.95 |
| 3 | Illinois monthly spending | Song and Baicker (2019) | 18 months | direct | scaled to this project's control-group level | -63.011 | -187.449 to +61.446 | 63.495 | +21.197 | +1.06 |
| 3 | Illinois monthly spending | Song and Baicker (2021) | 3 years | direct | as published | -24.825 | -100.083 to +50.417 | 38.394 | +21.197 | +0.75 |
| 3 | Illinois monthly spending | Song and Baicker (2021) | 3 years | direct | scaled to this project's control-group level | -36.317 | -146.415 to +73.756 | 56.167 | +21.197 | +0.78 |
| 3 | Illinois monthly spending | Baicker, Cutler and Song (2010) | not stated in the abstract | derived | as published | -41.420 | none | none | +21.197 | not calculated |
| 5 | Illinois any primary-care visit | Song and Baicker (2019) | 18 months | near | as published | -0.600 | -5.300 to +4.100 | 2.398 | +0.773 | +0.45 |
| 6 | Illinois current smoker | Song and Baicker (2019) | 18 months | direct | as published | -6.900 | -12.900 to -0.900 | 3.061 | -0.950 | +1.91 |
| 6 | Illinois current smoker | Song and Baicker (2019) | 18 months | direct | scaled to this project's control-group level | -2.045 | -3.823 to -0.267 | 0.907 | -0.950 | +1.04 |
| 6 | Illinois current smoker | Song and Baicker (2021) | 3 years | direct | as published | -1.610 | -4.990 to +1.760 | 1.722 | -0.950 | +0.37 |
| 6 | Illinois current smoker | Song and Baicker (2021) | 3 years | direct | scaled to this project's control-group level | -0.799 | -2.475 to +0.873 | 0.854 | -0.950 | -0.15 |
| 11 | Oregon got all needed care | Michalopoulos et al. (2011): Any unmet medical need | 12 months | near | per person covered, times this project's gain in coverage | +7.947 | none | 1.434 | +3.417 | -2.53 |
| 11 | Oregon got all needed care | Michalopoulos et al. (2011): Any unmet medical need | 12 months | near | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | +4.411 | none | 0.796 | +3.417 | -0.75 |
| 11 | Oregon got all needed care | Michalopoulos et al. (2011): Did not get medical care | 12 months | near | per person covered, times this project's gain in coverage | +9.377 | none | 1.395 | +3.417 | -3.39 |
| 11 | Oregon got all needed care | Michalopoulos et al. (2011): Did not get medical care | 12 months | near | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | +6.770 | none | 1.007 | +3.417 | -2.28 |
| 12 | Oregon cholesterol checked | Michalopoulos et al. (2011): Had a diagnostic test | 12 months | near | per person covered, times this project's gain in coverage | +5.772 | none | 1.454 | +4.088 | -0.95 |
| 12 | Oregon cholesterol checked | Michalopoulos et al. (2011): Had a diagnostic test | 12 months | near | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | +3.157 | none | 0.795 | +4.088 | +0.72 |

## 2. The curves

tau = how unsure the start value is. "1" = the standard error of the table above (a lower bound: it leaves out that the other trial had another programme, other people and another time span); "2" = twice that (arbitrary, to show how the numbers move). Each curve: centre, spread.

| # | Source | Variant | tau, in standard errors | Weight w | Start value alone (baseline 3) | Weighted guess | Baseline 1 | Baseline 2 |
|---|---|---|---|---|---|---|---|---|
| 1 | Song and Baicker (2019) | as published | 1 | 0.6115 | +0.200, 1.872 | -0.482, 1.703 | 0, 1.586 | -0.915, 1.773 |
| 1 | Song and Baicker (2019) | as published | 2 | 0.8629 | +0.200, 2.545 | -0.762, 1.749 | 0, 1.586 | -0.915, 1.773 |
| 1 | Song and Baicker (2021) | as published | 1 | 0.5298 | -1.100, 1.796 | -1.002, 1.688 | 0, 1.586 | -0.915, 1.773 |
| 1 | Song and Baicker (2021) | as published | 2 | 0.8184 | -1.100, 2.313 | -0.949, 1.741 | 0, 1.586 | -0.915, 1.773 |
| 1 | Penalvo et al. (2021) | as published | 1 | 0.3478 | -2.030, 1.688 | -1.642, 1.654 | 0, 1.586 | -0.915, 1.773 |
| 1 | Penalvo et al. (2021) | as published | 2 | 0.6808 | -2.030, 1.964 | -1.271, 1.716 | 0, 1.586 | -0.915, 1.773 |
| 2 | Song and Baicker (2019) | as published | 1 | 0.4809 | +2.700, 6.000 | +1.272, 5.723 | 0, 5.407 | -0.270, 6.045 |
| 2 | Song and Baicker (2019) | as published | 2 | 0.7875 | +2.700, 7.505 | +0.361, 5.915 | 0, 5.407 | -0.270, 6.045 |
| 3 | Song and Baicker (2019) | as published | 1 | 0.3602 | -35.464, 101.741 | -15.056, 99.455 | 0, 95.258 | +21.197, 106.502 |
| 3 | Song and Baicker (2019) | as published | 2 | 0.6925 | -35.464, 119.090 | +3.773, 103.175 | 0, 95.258 | +21.197, 106.502 |
| 3 | Song and Baicker (2019) | scaled to this project's control-group level | 1 | 0.6399 | -63.011, 114.480 | -9.124, 102.595 | 0, 95.258 | +21.197, 106.502 |
| 3 | Song and Baicker (2019) | scaled to this project's control-group level | 2 | 0.8767 | -63.011, 158.747 | +10.812, 105.180 | 0, 95.258 | +21.197, 106.502 |
| 3 | Song and Baicker (2021) | as published | 1 | 0.3939 | -24.825, 102.704 | -6.699, 99.838 | 0, 95.258 | +21.197, 106.502 |
| 3 | Song and Baicker (2021) | as published | 2 | 0.7222 | -24.825, 122.354 | +8.410, 103.501 | 0, 95.258 | +21.197, 106.502 |
| 3 | Song and Baicker (2021) | scaled to this project's control-group level | 1 | 0.5817 | -36.317, 110.584 | -2.861, 101.950 | 0, 95.258 | +21.197, 106.502 |
| 3 | Song and Baicker (2021) | scaled to this project's control-group level | 2 | 0.8476 | -36.317, 147.286 | +12.433, 104.867 | 0, 95.258 | +21.197, 106.502 |
| 5 | Song and Baicker (2019) | as published | 1 | 0.6167 | -0.600, 4.477 | +0.247, 4.062 | 0, 3.781 | +0.773, 4.227 |
| 5 | Song and Baicker (2019) | as published | 2 | 0.8655 | -0.600, 6.107 | +0.588, 4.170 | 0, 3.781 | +0.773, 4.227 |
| 6 | Song and Baicker (2019) | as published | 1 | 0.9703 | -6.900, 3.243 | -1.126, 1.193 | 0, 1.070 | -0.950, 1.197 |
| 6 | Song and Baicker (2019) | as published | 2 | 0.9924 | -6.900, 6.215 | -0.995, 1.196 | 0, 1.070 | -0.950, 1.197 |
| 6 | Song and Baicker (2019) | scaled to this project's control-group level | 1 | 0.7419 | -2.045, 1.403 | -1.233, 1.165 | 0, 1.070 | -0.950, 1.197 |
| 6 | Song and Baicker (2019) | scaled to this project's control-group level | 2 | 0.9200 | -2.045, 2.107 | -1.038, 1.187 | 0, 1.070 | -0.950, 1.197 |
| 6 | Song and Baicker (2021) | as published | 1 | 0.9119 | -1.610, 2.028 | -1.008, 1.186 | 0, 1.070 | -0.950, 1.197 |
| 6 | Song and Baicker (2021) | as published | 2 | 0.9764 | -1.610, 3.606 | -0.966, 1.194 | 0, 1.070 | -0.950, 1.197 |
| 6 | Song and Baicker (2021) | scaled to this project's control-group level | 1 | 0.7181 | -0.799, 1.369 | -0.907, 1.162 | 0, 1.070 | -0.950, 1.197 |
| 6 | Song and Baicker (2021) | scaled to this project's control-group level | 2 | 0.9106 | -0.799, 2.016 | -0.936, 1.186 | 0, 1.070 | -0.950, 1.197 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage | 1 | 0.6426 | +7.947, 2.574 | +5.036, 2.304 | 0, 2.138 | +3.417, 2.391 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage | 2 | 0.8779 | +7.947, 3.577 | +3.970, 2.361 | 0, 2.138 | +3.417, 2.391 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 1 | 0.3565 | +4.411, 2.282 | +4.057, 2.232 | 0, 2.138 | +3.417, 2.391 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 2 | 0.6891 | +4.411, 2.666 | +3.726, 2.315 | 0, 2.138 | +3.417, 2.391 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage | 1 | 0.6300 | +9.377, 2.553 | +5.623, 2.301 | 0, 2.138 | +3.417, 2.391 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage | 2 | 0.8720 | +9.377, 3.515 | +4.181, 2.360 | 0, 2.138 | +3.417, 2.391 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 1 | 0.4701 | +6.770, 2.364 | +5.194, 2.260 | 0, 2.138 | +3.417, 2.391 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 2 | 0.7802 | +6.770, 2.938 | +4.154, 2.338 | 0, 2.138 | +3.417, 2.391 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage | 1 | 0.6678 | +5.772, 2.514 | +4.647, 2.215 | 0, 2.051 | +4.088, 2.293 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage | 2 | 0.8894 | +5.772, 3.558 | +4.274, 2.267 | 0, 2.051 | +4.088, 2.293 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 1 | 0.3754 | +3.157, 2.199 | +3.506, 2.145 | 0, 2.051 | +4.088, 2.293 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 2 | 0.7063 | +3.157, 2.595 | +3.814, 2.224 | 0, 2.051 | +4.088, 2.293 |

## 3. Average gaps

Gap = score of the curve minus score of the baseline. Each cell holds three cases of what is true: "no effect" / "effect" / the curve itself. Exact formulas.

| # | Source | Variant | tau | Curve | Against baseline 1 | Against baseline 2 |
|---|---|---|---|---|---|---|
| 1 | Song and Baicker (2019) | as published | 1 | start value alone | -0.0132 / -0.0001 / +0.0168 | +0.0497 / -0.0783 / +0.0872 |
| 1 | Song and Baicker (2019) | as published | 1 | weighted guess | -0.0195 / +0.0634 / +0.0224 | +0.0434 / -0.0148 / +0.0137 |
| 1 | Song and Baicker (2019) | as published | 2 | start value alone | -0.0739 / -0.0087 / +0.1399 | -0.0110 / -0.0869 / +0.1590 |
| 1 | Song and Baicker (2019) | as published | 2 | weighted guess | -0.0452 / +0.0764 / +0.0546 | +0.0177 / -0.0017 / +0.0017 |
| 1 | Song and Baicker (2021) | as published | 1 | start value alone | -0.0877 / +0.0758 / +0.1117 | -0.0248 / -0.0024 / +0.0024 |
| 1 | Song and Baicker (2021) | as published | 1 | weighted guess | -0.0782 / +0.0765 / +0.0884 | -0.0153 / -0.0017 / +0.0015 |
| 1 | Song and Baicker (2021) | as published | 2 | start value alone | -0.0979 / +0.0509 / +0.1853 | -0.0351 / -0.0273 / +0.0393 |
| 1 | Song and Baicker (2021) | as published | 2 | weighted guess | -0.0680 / +0.0779 / +0.0817 | -0.0052 / -0.0002 / +0.0002 |
| 1 | Penalvo et al. (2021) | as published | 1 | start value alone | -0.3155 / -0.0176 / +0.3575 | -0.2526 / -0.0957 / +0.0868 |
| 1 | Penalvo et al. (2021) | as published | 1 | weighted guess | -0.2149 / +0.0339 / +0.2336 | -0.1521 / -0.0442 / +0.0385 |
| 1 | Penalvo et al. (2021) | as published | 2 | start value alone | -0.2493 / +0.0039 / +0.3787 | -0.1864 / -0.0742 / +0.0907 |
| 1 | Penalvo et al. (2021) | as published | 2 | weighted guess | -0.1217 / +0.0683 / +0.1423 | -0.0589 / -0.0098 / +0.0092 |
| 2 | Song and Baicker (2019) | as published | 1 | start value alone | -0.0484 / -0.0469 / +0.0592 | -0.0429 / -0.0532 / +0.0524 |
| 2 | Song and Baicker (2019) | as published | 1 | weighted guess | -0.0121 / -0.0107 / +0.0135 | -0.0066 / -0.0171 / +0.0154 |
| 2 | Song and Baicker (2019) | as published | 2 | start value alone | -0.0661 / -0.0453 / +0.1129 | -0.0606 / -0.0517 / +0.0760 |
| 2 | Song and Baicker (2019) | as published | 2 | weighted guess | -0.0041 / +0.0037 / +0.0047 | +0.0013 / -0.0027 / +0.0026 |
| 3 | Song and Baicker (2019) | as published | 1 | start value alone | -0.0282 / -0.0517 / +0.0321 | -0.0146 / -0.0683 / +0.0623 |
| 3 | Song and Baicker (2019) | as published | 1 | weighted guess | -0.0058 / -0.0144 / +0.0063 | +0.0079 / -0.0310 / +0.0271 |
| 3 | Song and Baicker (2019) | as published | 2 | start value alone | -0.0380 / -0.0376 / +0.0554 | -0.0244 / -0.0542 / +0.0673 |
| 3 | Song and Baicker (2019) | as published | 2 | weighted guess | -0.0029 / +0.0099 / +0.0033 | +0.0107 / -0.0066 / +0.0062 |
| 3 | Song and Baicker (2019) | scaled to this project's control-group level | 1 | start value alone | -0.0788 / -0.1031 / +0.1117 | -0.0652 / -0.1197 / +0.1381 |
| 3 | Song and Baicker (2019) | scaled to this project's control-group level | 1 | weighted guess | -0.0040 / -0.0030 / +0.0045 | +0.0096 / -0.0196 / +0.0182 |
| 3 | Song and Baicker (2019) | scaled to this project's control-group level | 2 | start value alone | -0.1171 / -0.0985 / +0.2591 | -0.1034 / -0.1150 / +0.2277 |
| 3 | Song and Baicker (2019) | scaled to this project's control-group level | 2 | weighted guess | -0.0063 / +0.0144 / +0.0074 | +0.0073 / -0.0022 / +0.0021 |
| 3 | Song and Baicker (2021) | as published | 1 | start value alone | -0.0150 / -0.0276 / +0.0173 | -0.0014 / -0.0442 / +0.0411 |
| 3 | Song and Baicker (2021) | as published | 1 | weighted guess | -0.0019 / -0.0023 / +0.0021 | +0.0117 / -0.0188 / +0.0166 |
| 3 | Song and Baicker (2021) | as published | 2 | start value alone | -0.0321 / -0.0218 / +0.0471 | -0.0185 / -0.0384 / +0.0497 |
| 3 | Song and Baicker (2021) | as published | 2 | weighted guess | -0.0043 / +0.0129 / +0.0049 | +0.0094 / -0.0037 / +0.0035 |
| 3 | Song and Baicker (2021) | scaled to this project's control-group level | 1 | start value alone | -0.0322 / -0.0428 / +0.0423 | -0.0186 / -0.0593 / +0.0640 |
| 3 | Song and Baicker (2021) | scaled to this project's control-group level | 1 | weighted guess | -0.0021 / +0.0036 / +0.0023 | +0.0115 / -0.0129 / +0.0119 |
| 3 | Song and Baicker (2021) | scaled to this project's control-group level | 2 | start value alone | -0.0761 / -0.0537 / +0.1443 | -0.0625 / -0.0703 / +0.1207 |
| 3 | Song and Baicker (2021) | scaled to this project's control-group level | 2 | weighted guess | -0.0068 / +0.0150 / +0.0080 | +0.0068 / -0.0016 / +0.0016 |
| 5 | Song and Baicker (2019) | as published | 1 | start value alone | -0.0150 / -0.0069 / +0.0194 | -0.0027 / -0.0218 / +0.0244 |
| 5 | Song and Baicker (2019) | as published | 1 | weighted guess | -0.0029 / +0.0106 / +0.0033 | +0.0094 / -0.0044 / +0.0040 |
| 5 | Song and Baicker (2019) | as published | 2 | start value alone | -0.0764 / -0.0427 / +0.1466 | -0.0641 / -0.0576 / +0.0992 |
| 5 | Song and Baicker (2019) | as published | 2 | weighted guess | -0.0082 / +0.0144 / +0.0097 | +0.0041 / -0.0005 / +0.0005 |
| 6 | Song and Baicker (2019) | as published | 1 | start value alone | -1.2709 / -0.7994 / +10.3188 | -1.1291 / -0.9763 / +6.3127 |
| 6 | Song and Baicker (2019) | as published | 1 | weighted guess | -0.1983 / +0.1722 / +0.2460 | -0.0565 / -0.0048 / +0.0047 |
| 6 | Song and Baicker (2019) | as published | 2 | start value alone | -0.8209 / -0.5285 / +15.3651 | -0.6790 / -0.7054 / +10.2932 |
| 6 | Song and Baicker (2019) | as published | 2 | weighted guess | -0.1554 / +0.1766 / +0.1935 | -0.0135 / -0.0003 / +0.0003 |
| 6 | Song and Baicker (2019) | scaled to this project's control-group level | 1 | start value alone | -0.4880 / +0.0347 / +0.8311 | -0.3462 / -0.1422 / +0.1941 |
| 6 | Song and Baicker (2019) | scaled to this project's control-group level | 1 | weighted guess | -0.2459 / +0.1638 / +0.2913 | -0.1040 / -0.0131 / +0.0124 |
| 6 | Song and Baicker (2019) | scaled to this project's control-group level | 2 | start value alone | -0.3376 / +0.0197 / +1.1227 | -0.1957 / -0.1572 / +0.3920 |
| 6 | Song and Baicker (2019) | scaled to this project's control-group level | 2 | weighted guess | -0.1703 / +0.1757 / +0.2091 | -0.0284 / -0.0012 / +0.0012 |
| 6 | Song and Baicker (2021) | as published | 1 | start value alone | -0.2577 / +0.0664 / +0.7759 | -0.1158 / -0.1105 / +0.2432 |
| 6 | Song and Baicker (2021) | as published | 1 | weighted guess | -0.1612 / +0.1763 / +0.1976 | -0.0193 / -0.0006 / +0.0005 |
| 6 | Song and Baicker (2021) | as published | 2 | start value alone | -0.3728 / -0.1162 / +2.2118 | -0.2309 / -0.2931 / +1.3420 |
| 6 | Song and Baicker (2021) | as published | 2 | weighted guess | -0.1469 / +0.1769 / +0.1823 | -0.0050 / -0.0000 / +0.0000 |
| 6 | Song and Baicker (2021) | scaled to this project's control-group level | 1 | start value alone | -0.0964 / +0.1670 / +0.1521 | +0.0455 / -0.0099 / +0.0121 |
| 6 | Song and Baicker (2021) | scaled to this project's control-group level | 1 | weighted guess | -0.1351 / +0.1762 / +0.1592 | +0.0068 / -0.0007 / +0.0006 |
| 6 | Song and Baicker (2021) | scaled to this project's control-group level | 2 | start value alone | -0.1531 / +0.0898 / +0.3990 | -0.0112 / -0.0871 / +0.1760 |
| 6 | Song and Baicker (2021) | scaled to this project's control-group level | 2 | weighted guess | -0.1397 / +0.1768 / +0.1711 | +0.0022 / -0.0001 / +0.0001 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage | 1 | start value alone | -2.0822 / -0.1139 / +3.0161 | -1.6335 / -0.6744 / +0.7819 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage | 1 | weighted guess | -1.0400 / +0.4527 / +1.2070 | -0.5913 / -0.1078 / +0.1001 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage | 2 | start value alone | -1.1557 / +0.1575 / +3.1661 | -0.7069 / -0.4030 / +0.8734 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage | 2 | weighted guess | -0.6179 / +0.5485 / +0.7532 | -0.1691 / -0.0120 / +0.0117 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 1 | start value alone | -0.8135 / +0.5183 / +0.9261 | -0.3647 / -0.0422 / +0.0384 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 1 | weighted guess | -0.7184 / +0.5405 / +0.7825 | -0.2697 / -0.0200 / +0.0175 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 2 | start value alone | -0.6130 / +0.5255 / +0.9487 | -0.1642 / -0.0350 / +0.0431 |
| 11 | Michalopoulos et al. (2011): Any unmet medical need | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 2 | weighted guess | -0.5652 / +0.5561 / +0.6624 | -0.1164 / -0.0043 / +0.0041 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage | 1 | start value alone | -2.9414 / -0.6245 / +4.1913 | -2.4927 / -1.1850 / +1.3514 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage | 1 | weighted guess | -1.2994 / +0.3603 / +1.5039 | -0.8506 / -0.2002 / +0.1854 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage | 2 | start value alone | -1.6243 / -0.1144 / +4.3297 | -1.1756 / -0.6749 / +1.4343 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage | 2 | weighted guess | -0.6854 / +0.5377 / +0.8345 | -0.2367 / -0.0228 / +0.0222 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 1 | start value alone | -1.7855 / +0.1236 / +2.1812 | -1.3367 / -0.4369 / +0.4270 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 1 | weighted guess | -1.1476 / +0.4250 / +1.2824 | -0.6989 / -0.1355 / +0.1212 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 2 | start value alone | -1.1891 / +0.2615 / +2.2313 | -0.7403 / -0.2989 / +0.4482 |
| 11 | Michalopoulos et al. (2011): Did not get medical care | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 2 | weighted guess | -0.6891 / +0.5387 / +0.8233 | -0.2404 / -0.0218 / +0.0208 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage | 1 | start value alone | -1.1608 / +0.7677 / +1.7410 | -0.4655 / -0.1010 / +0.1211 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage | 1 | weighted guess | -0.9582 / +0.8543 / +1.1180 | -0.2629 / -0.0144 / +0.0134 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage | 2 | start value alone | -0.6658 / +0.7561 / +1.9175 | +0.0294 / -0.1125 / +0.2321 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage | 2 | weighted guess | -0.7758 / +0.8671 / +0.9480 | -0.0805 / -0.0015 / +0.0015 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 1 | start value alone | -0.4493 / +0.8290 / +0.5167 | +0.2460 / -0.0397 / +0.0365 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 1 | weighted guess | -0.5812 / +0.8507 / +0.6357 | +0.1141 / -0.0180 / +0.0158 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 2 | start value alone | -0.3420 / +0.8346 / +0.5428 | +0.3532 / -0.0341 / +0.0431 |
| 12 | Michalopoulos et al. (2011): Had a diagnostic test | per person covered, times this project's gain in coverage, and scaled to this project's control-group level | 2 | weighted guess | -0.6412 / +0.8650 / +0.7543 | +0.0541 / -0.0037 / +0.0035 |

All numbers with six decimals: `start_values.csv`. Checks: `start_values_from_other_trials output.txt`, part 4.
