import math
from scipy import stats, integrate
def power_of_one_sided_t_test(number_of_companies, gain_in_spreads_between_companies, level=0.05):
    degrees = number_of_companies - 1
    critical = stats.t.ppf(1 - level, degrees)
    return 1 - stats.nct.cdf(critical, degrees, gain_in_spreads_between_companies * math.sqrt(number_of_companies))
print("LABEL: power, one-sided 5% t test, 30 companies, gain 0.45 spreads between companies")
print(round(power_of_one_sided_t_test(30, 0.45), 4))
print("LABEL: smallest number of companies with power at least 0.80, by gain in spreads between companies (t test | normal formula 6.1826/gain^2)")
for gain in (0.3, 0.2, 0.1):
    n = 2
    while power_of_one_sided_t_test(n, gain) < 0.80:
        n += 1
    print(gain, n, "|", round(6.1826 / gain ** 2, 1))
print("LABEL: gain found with power 0.80 by a given number of companies, normal formula sqrt(6.1826/n)")
for n in (30, 220, 6000, 12880, 16100 * 0.8):
    print(n, round(math.sqrt(6.1826 / n), 4))
print("LABEL: (1.6449+0.8416)^2 and its root")
z = stats.norm.ppf(0.95) + stats.norm.ppf(0.80)
print(round(z * z, 4), round(z, 4))
print("LABEL: smallest gain worth collecting of 2.4865 spreads of the estimate, in spreads between companies, for 30, 170, 620 companies")
print([round(z / math.sqrt(n), 4) for n in (30, 170, 620)])
print("LABEL: largest of 20 standard normal estimates: mean, and probability that it exceeds 1.6449")
density_of_maximum = lambda x: 20 * stats.norm.pdf(x) * stats.norm.cdf(x) ** 19
mean_of_maximum = integrate.quad(lambda x: x * density_of_maximum(x), -10, 10)[0]
print(round(mean_of_maximum, 4), round(1 - 0.95 ** 20, 4))
print("LABEL: complete cases: 0.9^10 ; share per measure needed for 80% complete with 10 measures")
print(round(0.9 ** 10, 4), round(0.8 ** 0.1, 5))
print("LABEL: log10(1.01)")
print(round(math.log10(1.01), 5))
print("LABEL: false-discovery step 0.10/144 ; smallest p with 200 and 2200 copies")
print(round(0.10 / 144, 6), round(1 / 201, 6), round(1 / 2201, 6))
print("LABEL: first batch 220+12*30+5*30+20 ; exploration share 150/750 ; stock rows 8501+7599 ; months at 750 a month ; months 2000-01 to 2025-12 ; 49/7599")
print(220 + 12 * 30 + 5 * 30 + 20, 150 / 750, 8501 + 7599, round((8501 + 7599) / 750, 2), 26 * 12, round(49 / 7599, 4))
print("LABEL: 0.6745 = normal quantile at 0.75")
print(round(stats.norm.ppf(0.75), 4))
