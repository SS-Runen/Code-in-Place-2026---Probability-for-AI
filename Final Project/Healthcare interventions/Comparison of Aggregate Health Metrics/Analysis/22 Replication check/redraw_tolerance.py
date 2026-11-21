"""How much a standard error from 2,000 redraws moves when other random numbers are used (2026-11-19).

Why: someone who repeats the calculation with another program, another numpy version or another seed draws other
random numbers. Their differences must equal the project's, because a difference uses no random number. Their
standard errors cannot be equal; this script measures how far apart they may be. For each of the twelve outcomes the
2,000 redraws are repeated OTHER_SEEDS times, each time with another seed purpose, and the standard errors are
compared with the project's reference value. A formula gives the expected size of that movement for a spread that
is estimated from draws of a normal curve: 1 / sqrt(2 x (draws - 1)).
Training copies only, through health_data; no test copy is read. Seeded: a rerun gives the same numbers.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np

import adopted_jobs as aj
import chance_check as cc

OTHER_SEEDS = 20


def main() -> None:
    print("redraws per standard error", cc.REDRAWS, "| other seeds per outcome", OTHER_SEEDS, "| movement the formula gives, percent of the standard error", round(100 / math.sqrt(2 * (cc.REDRAWS - 1)), 2))
    print("row | outcome | reference standard error | smallest with another seed | largest | spread of the other-seed values, percent of the reference | largest distance from the reference, percent | difference in standard errors: reference | closest to zero with another seed | farthest from zero")
    worst, all_relative = 0.0, []
    for job in aj.jobs():
        reference = float(aj.redraws(job).std(ddof=1))
        d = aj.difference(job)
        others = np.array([float(aj.redraws(job, f"replication check 2026-11-19, other seed {k}, row {job['row']}").std(ddof=1)) for k in range(1, OTHER_SEEDS + 1)])
        relative = 100 * (others - reference) / reference
        all_relative += list(relative)
        worst = max(worst, float(np.abs(relative).max()))
        print(job["row"], "|", job["label"], "|", round(reference, 3), "|", round(float(others.min()), 3), "|", round(float(others.max()), 3), "|",
              round(100 * float(others.std(ddof=1)) / reference, 2), "|", round(float(np.abs(relative).max()), 2), "|", round(d / reference, 2), "|", round(d / float(others.max()), 2), "|", round(d / float(others.min()), 2))
    a = np.abs(np.array(all_relative))
    print("all outcomes together | standard errors recalculated", len(a), "| largest distance from the reference, percent", round(worst, 2),
          "| within 3 percent", int((a <= 3).sum()), "| within 5 percent", int((a <= 5).sum()), "| within 7 percent", int((a <= 7).sum()), "| within 8 percent", int((a <= 8).sum()))


if __name__ == "__main__":
    main()
