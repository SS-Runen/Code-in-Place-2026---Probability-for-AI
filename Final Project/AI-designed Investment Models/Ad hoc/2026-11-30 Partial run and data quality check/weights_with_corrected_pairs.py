#!/usr/bin/env python3
"""How much two faults in the way the price tool pairs fiscal years moved the weights of its queue: the weights are measured as the tool measures them, and again with the pairs corrected.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's question of 20:01 (decision record, entry 457). A one-off of the folder `Ad hoc/2026-11-30 Partial run and data quality check/`.
It imports `General tools/price_collection.py` and changes no file: the tool's function `profit_outcomes` is replaced in memory for the second measurement only.

The two faults in `profit_outcomes` (found on 2026-11-30 by `causes_upstream.py` of this folder):
  1. a profit is filed under the calendar year of its fiscal year end. A company with two fiscal year ends in one calendar year (a year of 52 or 53 weeks that ends on January 1 and again on December 31, or a changed fiscal year)
     keeps only the later of the two, and the pair "this year against the year before" can then be two fiscal years that do not follow each other;
  2. the two profits of a pair are compared without a look at their currency.
The corrected form keeps every fiscal year end, pairs two fiscal year ends only if they lie 350 to 380 days apart, and only if the two profits are in one currency.

As in the tool, the outcomes are those of the training side only (the student's rule of entry 144). The weights are the AI's construction (decision record, entry 397) and ordered the price fetch until 12:39 on 2026-11-30.

Run from the variant folder:  python -I -B "Ad hoc/2026-11-30 Partial run and data quality check/weights_with_corrected_pairs.py"
Bounds: those of the price tool's command weights. Output: labels and data only.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import sys
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent


def main() -> int:
    spec = importlib.util.spec_from_file_location("price_collection", PROJECT / "General tools" / "price_collection.py")
    tool = importlib.util.module_from_spec(spec)
    sys.modules["price_collection"] = tool
    spec.loader.exec_module(tool)
    companies = tool.covered_companies()
    training = {company["id"] for company in companies if company["side"] == "training"}

    def corrected(wanted: set[str]):
        by_company: dict[str, dict[str, tuple[float, str]]] = defaultdict(dict)
        for row in tool.table(tool.PROFIT_TABLE):
            if row["company_number"] in wanted and tool.FIRST_YEAR <= int(row["fiscal_year_end"][:4]) <= tool.LAST_YEAR:
                by_company[row["company_number"]][row["fiscal_year_end"]] = (float(row["profit"]), row["unit"])
        positive, rose, yearly = {}, {}, {}
        for number, profits in by_company.items():
            ends = sorted(profits)
            yearly[number] = [1.0 if profits[end][0] > 0 else 0.0 for end in ends]
            if len(ends) >= tool.MIN_PERIODS:
                positive[number] = sum(yearly[number]) / len(ends)
            pairs = [profits[later][0] > profits[earlier][0] for earlier, later in zip(ends, ends[1:])
                     if 350 <= (dt.date.fromisoformat(later) - dt.date.fromisoformat(earlier)).days <= 380 and profits[earlier][1] == profits[later][1]]
            if len(pairs) >= tool.MIN_PERIODS:
                rose[number] = sum(pairs) / len(pairs)
        return positive, rose, yearly

    as_built = tool.profit_outcomes(training)
    again = corrected(training)
    for name, index in (("O1, share of fiscal years with a profit above zero", 0), ("O2, share of year pairs in which profit rose", 1)):
        first, second = as_built[index], again[index]
        both = set(first) & set(second)
        print(f"outcome | {name} | training companies with it as the tool computes it {len(first)} | with the pairs corrected {len(second)} | in both {len(both)} | of those, with another value {sum(abs(first[number] - second[number]) > 1e-12 for number in both)} | "
              f"largest change {max((abs(first[number] - second[number]) for number in both), default=0.0):.4f} | mean absolute change over those in both {sum(abs(first[number] - second[number]) for number in both) / max(1, len(both)):.6f}")
    _rows, weights_built, rho_built = tool.measured_weights(companies)
    tool.profit_outcomes = corrected
    _rows, weights_again, rho_again = tool.measured_weights(companies)
    for feature in tool.FEATURES:
        print(f"weight | {feature} | as the tool computes it {weights_built[feature]:.4f} | with the pairs corrected {weights_again[feature]:.4f} | change {weights_again[feature] - weights_built[feature]:+.4f}")
    print(f"rho | as the tool computes it {rho_built:.4f} | with the pairs corrected {rho_again:.4f} | change {rho_again - rho_built:+.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
