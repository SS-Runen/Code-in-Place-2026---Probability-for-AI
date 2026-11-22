# Baselines and weighted guesses: centre, spread and average gap

Made by `baselines_and_weights.py` on 2026-11-21 from the twelve training differences d and their standard errors s (`reference_results.csv` of the pipeline). No data copy was read. The weighted guess is an offer of the AI (decision record, entry 151); the student has not adopted it. Nothing here is a result of the project.

A guess is a normal curve for the test difference: a centre and a spread. Weighted guess with start value 0: centre = w × d, spread = s × √(4 + w). The weight w says how much of the training difference is carried over to the test copy. w = 0 is baseline 1 (no effect); w = 1 is baseline 2 (the training difference carried over).

## 1. The two baselines

| # | Outcome | Unit | Training difference d | Standard error s | d in standard errors | Baseline 1: centre, spread | Baseline 2: centre, spread |
|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure | mm Hg | -0.915 | 0.793 | -1.15 | 0, 1.586 | -0.915, 1.773 |
| 2 | Illinois high blood pressure | percentage points | -0.270 | 2.703 | -0.10 | 0, 5.407 | -0.270, 6.045 |
| 3 | Illinois monthly spending | dollars a month | +21.197 | 47.629 | +0.45 | 0, 95.258 | +21.197, 106.502 |
| 4 | Illinois any spending | percentage points | -0.465 | 1.127 | -0.41 | 0, 2.254 | -0.465, 2.520 |
| 5 | Illinois any primary-care visit | percentage points | +0.773 | 1.891 | +0.41 | 0, 3.781 | +0.773, 4.227 |
| 6 | Illinois current smoker | percentage points | -0.950 | 0.535 | -1.78 | 0, 1.070 | -0.950, 1.197 |
| 7 | Oregon systolic blood pressure | mm Hg | +0.092 | 0.374 | +0.25 | 0, 0.749 | +0.092, 0.837 |
| 8 | Oregon high blood pressure | percentage points | -0.522 | 1.141 | -0.46 | 0, 2.282 | -0.522, 2.551 |
| 9 | Oregon out-of-pocket spending | dollars a year | -68.787 | 43.390 | -1.59 | 0, 86.780 | -68.787, 97.023 |
| 10 | Oregon any out-of-pocket spending | percentage points | -3.728 | 1.114 | -3.35 | 0, 2.229 | -3.728, 2.492 |
| 11 | Oregon got all needed care | percentage points | +3.417 | 1.069 | +3.20 | 0, 2.138 | +3.417, 2.391 |
| 12 | Oregon cholesterol checked | percentage points | +4.088 | 1.025 | +3.99 | 0, 2.051 | +4.088, 2.293 |

## 2. Weighted guess with start value 0: centre and spread for five weights

Each cell: centre, spread.

| # | Outcome | w = 0 | w = 0.25 | w = 0.5 | w = 0.75 | w = 1 |
|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure | +0.000, 1.586 | -0.229, 1.635 | -0.458, 1.682 | -0.686, 1.728 | -0.915, 1.773 |
| 2 | Illinois high blood pressure | +0.000, 5.407 | -0.068, 5.573 | -0.135, 5.735 | -0.203, 5.892 | -0.270, 6.045 |
| 3 | Illinois monthly spending | +0.000, 95.258 | +5.299, 98.190 | +10.599, 101.037 | +15.898, 103.805 | +21.197, 106.502 |
| 4 | Illinois any spending | +0.000, 2.254 | -0.116, 2.323 | -0.232, 2.391 | -0.349, 2.456 | -0.465, 2.520 |
| 5 | Illinois any primary-care visit | +0.000, 3.781 | +0.193, 3.898 | +0.387, 4.011 | +0.580, 4.120 | +0.773, 4.227 |
| 6 | Illinois current smoker | +0.000, 1.070 | -0.238, 1.103 | -0.475, 1.135 | -0.713, 1.166 | -0.950, 1.197 |
| 7 | Oregon systolic blood pressure | +0.000, 0.749 | +0.023, 0.772 | +0.046, 0.794 | +0.069, 0.816 | +0.092, 0.837 |
| 8 | Oregon high blood pressure | +0.000, 2.282 | -0.131, 2.352 | -0.261, 2.420 | -0.392, 2.486 | -0.522, 2.551 |
| 9 | Oregon out-of-pocket spending | +0.000, 86.780 | -17.197, 89.451 | -34.394, 92.044 | -51.590, 94.566 | -68.787, 97.023 |
| 10 | Oregon any out-of-pocket spending | +0.000, 2.229 | -0.932, 2.297 | -1.864, 2.364 | -2.796, 2.429 | -3.728, 2.492 |
| 11 | Oregon got all needed care | +0.000, 2.138 | +0.854, 2.204 | +1.709, 2.268 | +2.563, 2.330 | +3.417, 2.391 |
| 12 | Oregon cholesterol checked | +0.000, 2.051 | +1.022, 2.114 | +2.044, 2.175 | +3.066, 2.235 | +4.088, 2.293 |

## 3. Average gap against baseline 1 (no effect)

Gap = score of the weighted guess minus score of the baseline; above zero means the guess scores higher on average. Each cell holds three cases of what is true: "no effect" / "effect" / the guess's own curve. Exact formulas.

| # | Outcome | w = 0 | w = 0.25 | w = 0.5 | w = 0.75 | w = 1 |
|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure | +0.0000 / +0.0000 / +0.0000 | -0.0046 / +0.0368 / +0.0049 | -0.0175 / +0.0608 / +0.0196 | -0.0373 / +0.0740 / +0.0441 | -0.0629 / +0.0781 / +0.0781 |
| 2 | Illinois high blood pressure | +0.0000 / +0.0000 / +0.0000 | -0.0004 / +0.0031 / +0.0004 | -0.0016 / +0.0050 / +0.0017 | -0.0033 / +0.0061 / +0.0037 | -0.0055 / +0.0064 / +0.0064 |
| 3 | Illinois monthly spending | +0.0000 / +0.0000 / +0.0000 | -0.0010 / +0.0079 / +0.0011 | -0.0038 / +0.0129 / +0.0043 | -0.0081 / +0.0157 / +0.0094 | -0.0136 / +0.0166 / +0.0166 |
| 4 | Illinois any spending | +0.0000 / +0.0000 / +0.0000 | -0.0009 / +0.0071 / +0.0010 | -0.0035 / +0.0118 / +0.0039 | -0.0074 / +0.0143 / +0.0086 | -0.0124 / +0.0151 / +0.0151 |
| 5 | Illinois any primary-care visit | +0.0000 / +0.0000 / +0.0000 | -0.0009 / +0.0071 / +0.0010 | -0.0035 / +0.0116 / +0.0038 | -0.0073 / +0.0141 / +0.0085 | -0.0123 / +0.0149 / +0.0149 |
| 6 | Illinois current smoker | +0.0000 / +0.0000 / +0.0000 | -0.0105 / +0.0833 / +0.0111 | -0.0395 / +0.1376 / +0.0443 | -0.0841 / +0.1676 / +0.0996 | -0.1419 / +0.1769 / +0.1769 |
| 7 | Oregon systolic blood pressure | +0.0000 / +0.0000 / +0.0000 | -0.0006 / +0.0043 / +0.0006 | -0.0022 / +0.0071 / +0.0024 | -0.0046 / +0.0086 / +0.0052 | -0.0076 / +0.0091 / +0.0091 |
| 8 | Oregon high blood pressure | +0.0000 / +0.0000 / +0.0000 | -0.0011 / +0.0082 / +0.0011 | -0.0040 / +0.0134 / +0.0044 | -0.0084 / +0.0163 / +0.0098 | -0.0141 / +0.0172 / +0.0172 |
| 9 | Oregon out-of-pocket spending | +0.0000 / +0.0000 / +0.0000 | -0.0084 / +0.0670 / +0.0089 | -0.0318 / +0.1107 / +0.0357 | -0.0677 / +0.1348 / +0.0801 | -0.1142 / +0.1423 / +0.1423 |
| 10 | Oregon any out-of-pocket spending | +0.0000 / +0.0000 / +0.0000 | -0.0361 / +0.2887 / +0.0384 | -0.1365 / +0.4772 / +0.1535 | -0.2908 / +0.5812 / +0.3452 | -0.4911 / +0.6134 / +0.6134 |
| 11 | Oregon got all needed care | +0.0000 / +0.0000 / +0.0000 | -0.0330 / +0.2638 / +0.0351 | -0.1247 / +0.4360 / +0.1402 | -0.2658 / +0.5310 / +0.3154 | -0.4487 / +0.5605 / +0.5605 |
| 12 | Oregon cholesterol checked | +0.0000 / +0.0000 / +0.0000 | -0.0511 / +0.4088 / +0.0543 | -0.1932 / +0.6757 / +0.2173 | -0.4117 / +0.8230 / +0.4887 | -0.6953 / +0.8687 / +0.8687 |

## 4. Average gap against baseline 2 (the training difference carried over)

Gap = score of the weighted guess minus score of the baseline; above zero means the guess scores higher on average. Each cell holds three cases of what is true: "no effect" / "effect" / the guess's own curve. Exact formulas.

| # | Outcome | w = 0 | w = 0.25 | w = 0.5 | w = 0.75 | w = 1 |
|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure | +0.0629 / -0.0781 / +0.0629 | +0.0582 / -0.0413 / +0.0353 | +0.0454 / -0.0173 / +0.0156 | +0.0256 / -0.0041 / +0.0039 | +0.0000 / +0.0000 / +0.0000 |
| 2 | Illinois high blood pressure | +0.0055 / -0.0064 / +0.0055 | +0.0050 / -0.0033 / +0.0030 | +0.0039 / -0.0014 / +0.0013 | +0.0022 / -0.0003 / +0.0003 | +0.0000 / +0.0000 / +0.0000 |
| 3 | Illinois monthly spending | +0.0136 / -0.0166 / +0.0136 | +0.0126 / -0.0087 / +0.0076 | +0.0098 / -0.0036 / +0.0033 | +0.0055 / -0.0009 / +0.0008 | +0.0000 / +0.0000 / +0.0000 |
| 4 | Illinois any spending | +0.0124 / -0.0151 / +0.0124 | +0.0115 / -0.0079 / +0.0069 | +0.0089 / -0.0033 / +0.0030 | +0.0050 / -0.0008 / +0.0007 | +0.0000 / +0.0000 / +0.0000 |
| 5 | Illinois any primary-care visit | +0.0123 / -0.0149 / +0.0123 | +0.0114 / -0.0078 / +0.0068 | +0.0088 / -0.0033 / +0.0030 | +0.0050 / -0.0008 / +0.0007 | +0.0000 / +0.0000 / +0.0000 |
| 6 | Illinois current smoker | +0.1419 / -0.1769 / +0.1419 | +0.1314 / -0.0936 / +0.0797 | +0.1024 / -0.0393 / +0.0354 | +0.0578 / -0.0093 / +0.0088 | +0.0000 / +0.0000 / +0.0000 |
| 7 | Oregon systolic blood pressure | +0.0076 / -0.0091 / +0.0076 | +0.0071 / -0.0048 / +0.0042 | +0.0055 / -0.0020 / +0.0018 | +0.0031 / -0.0005 / +0.0004 | +0.0000 / +0.0000 / +0.0000 |
| 8 | Oregon high blood pressure | +0.0141 / -0.0172 / +0.0141 | +0.0131 / -0.0091 / +0.0078 | +0.0102 / -0.0038 / +0.0034 | +0.0057 / -0.0009 / +0.0008 | +0.0000 / +0.0000 / +0.0000 |
| 9 | Oregon out-of-pocket spending | +0.1142 / -0.1423 / +0.1142 | +0.1058 / -0.0753 / +0.0641 | +0.0824 / -0.0316 / +0.0285 | +0.0465 / -0.0075 / +0.0071 | +0.0000 / +0.0000 / +0.0000 |
| 10 | Oregon any out-of-pocket spending | +0.4911 / -0.6134 / +0.4911 | +0.4550 / -0.3247 / +0.2761 | +0.3546 / -0.1363 / +0.1227 | +0.2003 / -0.0323 / +0.0307 | +0.0000 / +0.0000 / +0.0000 |
| 11 | Oregon got all needed care | +0.4487 / -0.5605 / +0.4487 | +0.4157 / -0.2967 / +0.2523 | +0.3240 / -0.1245 / +0.1121 | +0.1830 / -0.0295 / +0.0280 | +0.0000 / +0.0000 / +0.0000 |
| 12 | Oregon cholesterol checked | +0.6953 / -0.8687 / +0.6953 | +0.6441 / -0.4598 / +0.3910 | +0.5021 / -0.1930 / +0.1737 | +0.2835 / -0.0457 / +0.0434 | +0.0000 / +0.0000 / +0.0000 |

## 5. Two rules of thumb for the weight

Named by the AI in entry 151; neither is a derived optimum. One outcome: w = 1 − (s / d)², not below 0. Whole study: w = 1 − 1 / (mean of (d / s)² over the study's six outcomes), not below 0; this assumes that the six outcomes are separate pieces of evidence, although they are measured on the same people. The three numbers of a gap cell are the three cases as above.

| # | Outcome | Rule | Weight w | Centre | Spread | Gap against baseline 1 | Gap against baseline 2 |
|---|---|---|---|---|---|---|---|
| 1 | Illinois systolic blood pressure | one outcome | 0.2493 | -0.228 | 1.635 | -0.0046 / +0.0367 / +0.0049 | +0.0583 / -0.0414 / +0.0353 |
| 1 | Illinois systolic blood pressure | whole study | 0.0000 | +0.000 | 1.586 | +0.0000 / +0.0000 / +0.0000 | +0.0629 / -0.0781 / +0.0629 |
| 2 | Illinois high blood pressure | one outcome | 0.0000 | +0.000 | 5.407 | +0.0000 / +0.0000 / +0.0000 | +0.0055 / -0.0064 / +0.0055 |
| 2 | Illinois high blood pressure | whole study | 0.0000 | +0.000 | 5.407 | +0.0000 / +0.0000 / +0.0000 | +0.0055 / -0.0064 / +0.0055 |
| 3 | Illinois monthly spending | one outcome | 0.0000 | +0.000 | 95.258 | +0.0000 / +0.0000 / +0.0000 | +0.0136 / -0.0166 / +0.0136 |
| 3 | Illinois monthly spending | whole study | 0.0000 | +0.000 | 95.258 | +0.0000 / +0.0000 / +0.0000 | +0.0136 / -0.0166 / +0.0136 |
| 4 | Illinois any spending | one outcome | 0.0000 | +0.000 | 2.254 | +0.0000 / +0.0000 / +0.0000 | +0.0124 / -0.0151 / +0.0124 |
| 4 | Illinois any spending | whole study | 0.0000 | +0.000 | 2.254 | +0.0000 / +0.0000 / +0.0000 | +0.0124 / -0.0151 / +0.0124 |
| 5 | Illinois any primary-care visit | one outcome | 0.0000 | +0.000 | 3.781 | +0.0000 / +0.0000 / +0.0000 | +0.0123 / -0.0149 / +0.0123 |
| 5 | Illinois any primary-care visit | whole study | 0.0000 | +0.000 | 3.781 | +0.0000 / +0.0000 / +0.0000 | +0.0123 / -0.0149 / +0.0123 |
| 6 | Illinois current smoker | one outcome | 0.6827 | -0.649 | 1.158 | -0.0707 / +0.1617 / +0.0826 | +0.0712 / -0.0152 / +0.0142 |
| 6 | Illinois current smoker | whole study | 0.0000 | +0.000 | 1.070 | +0.0000 / +0.0000 / +0.0000 | +0.1419 / -0.1769 / +0.1419 |
| 7 | Oregon systolic blood pressure | one outcome | 0.0000 | +0.000 | 0.749 | +0.0000 / +0.0000 / +0.0000 | +0.0076 / -0.0091 / +0.0076 |
| 7 | Oregon systolic blood pressure | whole study | 0.8503 | +0.078 | 0.824 | -0.0057 / +0.0089 / +0.0067 | +0.0019 / -0.0002 / +0.0002 |
| 8 | Oregon high blood pressure | one outcome | 0.0000 | +0.000 | 2.282 | +0.0000 / +0.0000 / +0.0000 | +0.0141 / -0.0172 / +0.0141 |
| 8 | Oregon high blood pressure | whole study | 0.8503 | -0.444 | 2.513 | -0.0106 / +0.0169 / +0.0125 | +0.0036 / -0.0003 / +0.0003 |
| 9 | Oregon out-of-pocket spending | one outcome | 0.6021 | -41.417 | 93.082 | -0.0450 / +0.1227 / +0.0517 | +0.0691 / -0.0195 / +0.0180 |
| 9 | Oregon out-of-pocket spending | whole study | 0.8503 | -58.491 | 95.560 | -0.0851 / +0.1396 / +0.1030 | +0.0290 / -0.0026 / +0.0025 |
| 10 | Oregon any out-of-pocket spending | one outcome | 0.9107 | -3.395 | 2.469 | -0.4147 / +0.6094 / +0.5088 | +0.0764 / -0.0040 / +0.0039 |
| 10 | Oregon any out-of-pocket spending | whole study | 0.8503 | -3.170 | 2.454 | -0.3661 / +0.6021 / +0.4436 | +0.1250 / -0.0113 / +0.0110 |
| 11 | Oregon got all needed care | one outcome | 0.9021 | +3.083 | 2.367 | -0.3725 / +0.5561 / +0.4562 | +0.0762 / -0.0044 / +0.0043 |
| 11 | Oregon got all needed care | whole study | 0.8503 | +2.906 | 2.355 | -0.3345 / +0.5501 / +0.4053 | +0.1142 / -0.0103 / +0.0100 |
| 12 | Oregon cholesterol checked | one outcome | 0.9371 | +3.831 | 2.278 | -0.6183 / +0.8659 / +0.7628 | +0.0769 / -0.0028 / +0.0027 |
| 12 | Oregon cholesterol checked | whole study | 0.8503 | +3.476 | 2.258 | -0.5183 / +0.8526 / +0.6282 | +0.1770 / -0.0160 / +0.0156 |

All numbers with six decimals: `weighted_guesses.csv`. Checks of the formulas: `baselines_and_weights output.txt`, part 4.
