"""Scratch: SIMULATED. Timing of one world of part C and margins of the small test sizes over several seeds."""
import importlib.util, sys, time
import numpy as np
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("mended", sys.argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
start = time.perf_counter()
r = m.part_c_results(np.random.default_rng(1), placebo_series=2000)
print("seconds_one_world_2000_placebo_series", round(time.perf_counter() - start, 2))
start = time.perf_counter()
margins = []
for seed in range(40):
    r = m.part_c_results(np.random.default_rng(seed), months=96, companies_train=40, companies_held=40, placebo_series=40, resamples=50, bins=6)
    margins.append((r["common_part_itself_gain_by_company_straight_line_model"], r["placebo_gains_by_company_straight_line_model_centre_median"]))
margins = np.array(margins)
print("seconds_40_small_worlds", round(time.perf_counter() - start, 2))
print("small part C: min common gain", margins[:, 0].min(), "max centre", margins[:, 1].max(), "min difference", (margins[:, 0] - margins[:, 1]).min(), "min ratio common/centre", (margins[:, 0] / margins[:, 1]).min())
start = time.perf_counter()
d = np.array([m.one_replication(np.random.default_rng(seed), 0.3, companies=40, length=48, copies=40) for seed in range(200)])
print("seconds_200_small_replications_D", round(time.perf_counter() - start, 2))
print("small part D: share real above floor", (d[:, 0] > d[:, 1]).mean(), "min of real - floor", (d[:, 0] - d[:, 1]).min())
start = time.perf_counter()
s = m.shares_above_estimated_floor(np.random.default_rng(5), 200, batches=2, rows=500)
print("part A small: n", s.size, "mean", s.mean(), "sd", s.std(), "min", s.min(), "max", s.max())
means = [m.shares_above_estimated_floor(np.random.default_rng(seed), 200, batches=2, rows=500).mean() for seed in range(50)]
print("part A small over 50 seeds: min mean", min(means), "max mean", max(means))
x = m.persistent_series(np.random.default_rng(3), 3, 50000, 0.95)
print("lag-1 autocorrelations", [float(np.corrcoef(row[:-1], row[1:])[0, 1]) for row in x], "variances", x.var(axis=1))
print(m.verdict_shares(np.random.default_rng(2), 30, 50.0, repetitions=2000, placebos=200))
print(m.verdict_shares(np.random.default_rng(2), 30, 0.2, repetitions=2000, placebos=200))
