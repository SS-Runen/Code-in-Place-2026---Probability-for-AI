#!/usr/bin/env python3
"""How many companies are processed, by stage and tier; and what the remaining agent reads would cost in tokens, plan limits and time, from the measured runs.

Written by the AI (Claude Fable 5.2) on 2026-11-27 for the student's questions of that day (decision record, entry 378): "How many companies' data has been processed so far?" and "Can you estimate how long it would take and how much it would cost to run the analysis on all remaining unprocessed companies that meet the criteria for tiers A to E?"
One-off analysis; nothing imports from here. It reads tables of the project and of this folder and changes none of them.

Commands (each writes its tables into this folder and refuses to replace a table unless --overwrite is given):
  progress   counts companies by data path and tier; the text path by tier (in the run, in the fixed order of the agent reads, answered, not answered, with a stock symbol);
             the companies with profit by fiscal year, 5 or more fiscal years with a listed price and an operating business, by tier; the values on disk by product
  estimate   reads `helper agents - tokens, time and effort.tsv` (written by agent_usage.py) and `usage between two readings.tsv` (written by usage_readings.py);
             computes, per agent read of the kind used from line 239 on (Sonnet, effort high, with search hits): tokens, cost at list prices, minutes, and points of the plan's limits,
             with and without the main session that started the agents; then the totals for the lines that have no answer, by tier

The tiers are those of the table `economies - companies, series on disk, sources read, tier.tsv` of this folder (the tier rule of the morning, applied to the source lists that a program fetched for every area).
Output: labels and data only. The explanations are in the report of this folder.
"""
from __future__ import annotations

import argparse
import csv
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT = HERE.parent.parent
RUN = VARIANT / "Ad hoc" / "2026-11-26 Search methods" / "run on the remaining reports"
NOT_OPERATING = ("shell company formed to buy a business", "commodity pool or trust holding one asset")
PATH_PROFIT = "tagged facts, profit by fiscal year"
PATH_TEXT = "report text"
TIER_ORDER = ["A", "B", "C", "D", "E", "U"]
SPOT_CHECK_KIND = "v3 with search hits"
MAX_ROWS = 2_000_000


def table(path: Path):
    with open(path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number > MAX_ROWS:
                raise ValueError(f"{path.name} has more rows than MAX_ROWS")
            yield row


def write_table(path: Path, rows: list[dict], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refused | the table exists; pass --overwrite to replace it | {path.name}")
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"table | {path.name} | rows {len(rows)}")


def companies_with_tier() -> list[dict]:
    tier_of = {row["home_economy"]: row["tier"][:1] for row in table(HERE / "economies - companies, series on disk, sources read, tier.tsv")}
    rows = []
    for row in table(HERE / "companies - home economy and completeness.tsv"):
        row["tier"] = tier_of[row["home_economy"]] if row["home_economy"] else "U"
        rows.append(row)
    return rows


def command_progress(arguments: argparse.Namespace) -> int:
    companies = companies_with_tier()
    by_number = {row["company_number"]: row for row in companies}
    print(f"companies of the list | {len(companies)} | with a home economy (tiers A to E) | {sum(1 for row in companies if row['tier'] != 'U')} | without | {sum(1 for row in companies if row['tier'] == 'U')}")

    paths = Counter((row["data_path"], row["tier"]) for row in companies)
    path_rows = []
    for path in sorted({key[0] for key in paths}, key=lambda name: -sum(paths[(name, tier)] for tier in TIER_ORDER)):
        entry = {"data_path": path, "companies": sum(paths[(path, tier)] for tier in TIER_ORDER)}
        entry.update({f"tier_{tier}": paths[(path, tier)] for tier in TIER_ORDER})
        entry["tiers_A_to_E"] = entry["companies"] - entry["tier_U"]
        path_rows.append(entry)
        print("data path | " + " | ".join(f"{key} {value}" for key, value in entry.items()))
    write_table(HERE / "progress - companies by data path and tier.tsv", path_rows, arguments.overwrite)

    order = [line.strip() for line in (RUN / "spot checks" / "order of the spot checks.txt").read_text(encoding="utf-8").split("\n") if line.strip()]
    answered = {path.stem for path in (RUN / "spot checks" / "answers").glob("*.tsv")}
    in_run = {row["cik"] for row in table(RUN / "reports to run.tsv")}
    print(f"text run | reports in the run | {len(in_run)} | lines of the fixed order | {len(order)} | answer files | {len(answered)} | lines with an answer | {sum(1 for number in order if number in answered)} | lines without | {sum(1 for number in order if number not in answered)} | answer files outside the order | {len(answered - set(order))}")
    print(f"text run | first line without an answer | {next((index + 1 for index, number in enumerate(order) if number not in answered), '-')} | lines with an answer after it | {sum(1 for index, number in enumerate(order) if number in answered and index + 1 > next((i + 1 for i, n in enumerate(order) if n not in answered), len(order)))}")
    text_rows = []
    for tier in TIER_ORDER + ["all", "A to E"]:
        members = [row for row in companies if row["data_path"] == PATH_TEXT and (tier == "all" or row["tier"] == tier or (tier == "A to E" and row["tier"] != "U"))]
        numbers = {row["company_number"] for row in members}
        ordered = [number for number in order if number in numbers]
        open_lines = [number for number in ordered if number not in answered]
        text_rows.append({"tier": tier, "companies_of_the_text_path": len(members), "reports_in_the_run": len(numbers & in_run), "lines_of_the_fixed_order": len(ordered), "with_an_answer": len(ordered) - len(open_lines), "without_an_answer": len(open_lines),
                          "without_an_answer_and_with_a_symbol": sum(1 for number in open_lines if int(by_number[number]["symbols"] or 0) > 0), "with_an_answer_and_with_a_symbol": sum(1 for number in ordered if number in answered and int(by_number[number]["symbols"] or 0) > 0),
                          "companies_with_a_symbol": sum(1 for row in members if int(row["symbols"] or 0) > 0), "training_side_without_an_answer": sum(1 for number in open_lines if by_number[number]["side"] == "training")})
        print("text path | " + " | ".join(f"{key} {value}" for key, value in text_rows[-1].items()))
    outside = [number for number in order if number not in by_number or by_number[number]["data_path"] != PATH_TEXT]
    print(f"text run | lines of the fixed order whose company is not on the text path of the companies table | {len(outside)}")
    write_table(HERE / "progress - text path by tier.tsv", text_rows, arguments.overwrite)

    core_rows = []
    for tier in TIER_ORDER + ["all", "A to E"]:
        members = [row for row in companies if tier == "all" or row["tier"] == tier or (tier == "A to E" and row["tier"] != "U")]
        profit = [row for row in members if row["data_path"] == PATH_PROFIT]
        five = [row for row in profit if int(row["years_with_profit_and_price"] or 0) >= 5]
        core = [row for row in five if row["finer_kind"] not in NOT_OPERATING and row["kind"] not in NOT_OPERATING]
        core_rows.append({"tier": tier, "companies": len(members), "profit_by_fiscal_year": len(profit), "fiscal_years_with_profit": sum(int(row["profit_years_2010_2025"] or 0) for row in profit),
                          "with_a_symbol": sum(1 for row in profit if int(row["symbols"] or 0) > 0), "five_or_more_years_of_profit_and_price": len(five), "of_these_an_operating_business": len(core),
                          "all_six_other_items_tagged": sum(1 for row in core if row["items_of_6"] == "6"), "training_side_of_the_operating": sum(1 for row in core if row["side"] == "training")})
        print("tagged facts | " + " | ".join(f"{key} {value}" for key, value in core_rows[-1].items()))
    write_table(HERE / "progress - tagged facts by tier.tsv", core_rows, arguments.overwrite)

    statuses = Counter()
    lines = 0
    for path in sorted((RUN / "spot checks" / "answers").glob("*.tsv")):
        for row in table(path):
            lines += 1
            statuses[(row.get("status") or "").strip()] += 1
    print(f"values on disk | agent answers | files {len(answered)} | lines {lines} | by status {dict(statuses.most_common())}")
    print(f"values on disk | accepted by programs without an agent | {sum(1 for _row in table(RUN / 'spot checks' / 'accepted values.tsv'))} | settled by the identity rule | {sum(1 for _row in table(RUN / 'spot checks' / 'settled by identity.tsv'))}")
    profit_rows = sum(1 for _row in table(VARIANT / "Processed data" / "Company profit" / "profit by company and year.tsv"))
    picks = sum(1 for _row in table(VARIANT / "Processed data" / "Values from report text" / "chosen values.tsv"))
    print(f"values on disk | profit by company and fiscal year, rows | {profit_rows} | picks of the pattern reader | {picks}")
    return 0


def parse_main_tokens(text: str) -> dict[str, dict[str, int]]:
    result = {}
    for part in text.split("; "):
        match = re.match(r"(\S+): fresh input (\d+), cache write (\d+), cache read (\d+), output (\d+)", part)
        if match:
            result[match.group(1)] = {"input": int(match.group(2)), "cache_write_5m": int(match.group(3)), "cache_write_1h": 0, "cache_read": int(match.group(4)), "output": int(match.group(5))}
    return result


def command_estimate(arguments: argparse.Namespace) -> int:
    prices = {row["model_id"]: {key: float(row[key]) for key in ("input", "cache_write_5m", "cache_write_1h", "cache_read", "output")} for row in table(HERE / "prices used for the estimate.tsv")}
    agents = [row for row in table(HERE / "helper agents - tokens, time and effort.tsv") if row["kind_of_job"] == SPOT_CHECK_KIND and row["effort_asked"] == "high"]
    costs = sorted(float(row["cost_usd_at_list_prices"]) for row in agents)
    seconds = sorted(int(row["seconds"]) for row in agents if row["seconds"])
    tokens = {key: sum(int(row[key]) for row in agents) for key in ("fresh_input_tokens", "cache_write_5m_tokens", "cache_write_1h_tokens", "cache_read_tokens", "output_tokens", "all_tokens")}
    agent_mean = statistics.fmean(costs)
    print(f"agent read (Sonnet, effort high, with search hits) | agents measured | {len(agents)} | tokens of all kinds, mean | {tokens['all_tokens'] / len(agents):.0f} | of them read from the cache, percent | {tokens['cache_read_tokens'] / tokens['all_tokens'] * 100:.1f} | output tokens, mean | {tokens['output_tokens'] / len(agents):.0f}")
    print(f"agent read | cost at list prices, USD | mean {agent_mean:.4f} | median {statistics.median(costs):.4f} | first decile {costs[len(costs) // 10]:.4f} | ninth decile {costs[len(costs) * 9 // 10]:.4f} | highest {costs[-1]:.4f} | sum {sum(costs):.2f}")
    print(f"agent read | seconds from the first to the last line of the agent's transcript | mean {statistics.fmean(seconds):.1f} | median {statistics.median(seconds):.0f} | ninth decile {seconds[len(seconds) * 9 // 10]}")

    chosen = []
    for row in table(HERE / "usage between two readings.tsv"):
        kinds = [part.split(": ")[0] for part in row["agent_launches_by_kind"].split("; ") if part]
        main = parse_main_tokens(row["main_session_tokens_by_model"])
        if int(row["agent_launches"]) >= 10 and kinds and all(kind.startswith(SPOT_CHECK_KIND) and "effort high" in kind for kind in kinds) and set(main) == {"claude-sonnet-5-5"}:
            chosen.append((row, main["claude-sonnet-5-5"]))
    launches = sum(int(row["agent_launches"]) for row, _main in chosen)
    minutes = sum(float(row["minutes"]) for row, _main in chosen)
    five = sum(int(row["five_hour_points"]) for row, _main in chosen)
    weekly = sum(int(row["weekly_all_points"]) for row, _main in chosen)
    main_cost = sum(sum(main[key] * prices["claude-sonnet-5-5"][key] for key in main) / 1e6 for _row, main in chosen)
    main_cache_read = sum(main["cache_read"] for _row, main in chosen)
    per = {"minutes": minutes / launches, "five_hour_points": five / launches, "weekly_points": weekly / launches, "main_cost": main_cost / launches}
    rates = [(float(row["minutes"]) / int(row["agent_launches"]), int(row["five_hour_points"]) / int(row["agent_launches"])) for row, _main in chosen]
    print(f"intervals between two usage readings with 10 or more agent reads of this kind and a Sonnet main session | {len(chosen)} | agent reads in them | {launches} | minutes | {minutes:.1f} | points of the 5-hour limit | {five} | points of the weekly limit for all models | {weekly}")
    print(f"per agent read, main session included | minutes {per['minutes']:.3f} (lowest interval {min(rate[0] for rate in rates):.3f}, highest {max(rate[0] for rate in rates):.3f}) | points of the 5-hour limit {per['five_hour_points']:.4f} (lowest {min(rate[1] for rate in rates):.4f}, highest {max(rate[1] for rate in rates):.4f}) | points of the weekly limit {per['weekly_points']:.4f}")
    print(f"main session per agent read | tokens read from the cache, mean | {main_cache_read / launches:.0f} | cost at list prices, USD | {per['main_cost']:.4f} | share of main session in the cost of a read, percent | {per['main_cost'] / (per['main_cost'] + agent_mean) * 100:.1f}")
    share_agent = agent_mean / (agent_mean + per["main_cost"])

    text_rows = {row["tier"]: row for row in table(HERE / "progress - text path by tier.tsv")}
    out = []
    for tier in TIER_ORDER + ["A to E", "all"]:
        count = int(text_rows[tier]["without_an_answer"])
        windows = count * per["five_hour_points"] / 100
        entry = {"tier": tier, "lines_without_an_answer": count, "of_them_with_a_symbol": text_rows[tier]["without_an_answer_and_with_a_symbol"],
                 "agents_usd_at_list_prices": f"{count * agent_mean:.2f}", "main_session_usd_at_list_prices": f"{count * per['main_cost']:.2f}", "together_usd": f"{count * (agent_mean + per['main_cost']):.2f}",
                 "running_hours": f"{count * per['minutes'] / 60:.2f}", "five_hour_limits_used": f"{windows:.2f}", "weekly_limit_points": f"{count * per['weekly_points']:.1f}",
                 "if_a_program_starts_the_agents_usd": f"{count * agent_mean:.2f}", "if_a_program_starts_the_agents_five_hour_limits": f"{windows * share_agent:.2f}", "if_a_program_starts_the_agents_weekly_points": f"{count * per['weekly_points'] * share_agent:.1f}"}
        out.append(entry)
        print("remaining agent reads | " + " | ".join(f"{key} {value}" for key, value in entry.items()))
    write_table(HERE / "estimate - remaining agent reads by tier.tsv", out, arguments.overwrite)

    reads = [row for row in table(HERE / "helper agents - tokens, time and effort.tsv") if row["kind_of_job"] == "reference read" and row["effort_asked"] == "(not given)"]
    read_costs = sorted(float(row["cost_usd_at_list_prices"]) for row in reads)
    read_seconds = sorted(int(row["seconds"]) for row in reads if row["seconds"])
    print(f"whole-report read (Sonnet, no effort given; the transcripts write medium) | agents measured | {len(reads)} | cost at list prices, USD: mean {statistics.fmean(read_costs):.4f} median {statistics.median(read_costs):.4f} ninth decile {read_costs[len(read_costs) * 9 // 10]:.4f} | seconds: mean {statistics.fmean(read_seconds):.1f} median {statistics.median(read_seconds):.0f}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("progress", "estimate"):
        commands.add_parser(name).add_argument("--overwrite", action="store_true", help="replace this command's own tables")
    arguments = parser.parse_args()
    return {"progress": command_progress, "estimate": command_estimate}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
