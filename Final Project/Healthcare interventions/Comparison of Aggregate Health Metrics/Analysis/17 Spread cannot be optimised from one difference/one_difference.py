"""Can the spread of the curve for a difference be found by maximising the likelihood of that difference?

Arithmetic only; no data file is read. The two numbers used are the Illinois blood pressure difference in the
training copy (-0.915 mm Hg) and its standard error from the redraws (0.793), both shown to the student before.
The height of a normal curve at its own centre is 1 / (spread x root of 2 pi). With one observed difference and
the centre placed on it, that height is the likelihood, and it grows without limit as the spread shrinks.
"""
import math

from scipy.stats import norm

DIFFERENCE, STANDARD_ERROR = -0.915, 0.793
print("spread of the curve | likelihood of the one observed difference, centre on the difference | log10")
for spread in (STANDARD_ERROR, 0.1, 0.01, 0.001):
    height = norm.pdf(DIFFERENCE, loc=DIFFERENCE, scale=spread)
    print(spread, "|", round(float(height), 3), "|", round(math.log10(height), 3))
print("share of a normal curve within 1.96 standard errors of its centre, percent", round(100 * (2 * norm.cdf(1.96) - 1), 2))
