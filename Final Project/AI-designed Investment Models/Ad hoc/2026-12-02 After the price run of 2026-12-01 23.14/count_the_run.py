"""Counts of the price run of 2026-12-01 23.14, read from the program's printed output and from the price files it names.

Written by the AI (Claude Opus 5.5) on 2026-12-02. It sends no request and writes nothing: it prints labels and counts only.
Each price file named by a "fetched" line is judged by its first 400 characters with the price tool's own functions (`answer_kind` for Alpha Vantage, `tiingo_answer_kind` for Tiingo), the same test the loop applied when it accepted the file.
No value of a price provider is printed.

Run from the variant folder:
    ulimit -v 2000000 && timeout 120 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "Ad hoc/2026-12-02 After the price run of 2026-12-01 23.14/count_the_run.py"
"""
import importlib.util
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path.cwd()
RUN_OUTPUT = PROJECT / "Processed data" / "Price collection" / "collection loop run of 2026-12-01 23.14 by the queue of the keyed draw (output of the program).txt"
FETCH_LOG = PROJECT / "Processed data" / "Price collection" / "fetch log.tsv"
DOWNLOADS = PROJECT / "Data downloads"
RUN_START, RUN_END = "2026-12-01 23:14:57", "2026-12-02 06:41:13"  # the start written in the decision record (entry 494) and the modification time of the output file


def load_price_tool():
    """The price tool as a module, for its two answer classifiers."""
    spec = importlib.util.spec_from_file_location("price_collection", PROJECT / "General tools" / "price_collection.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fields_of(line: str) -> list[str]:
    """The fields of one printed line, split at ' | '. Pure."""
    return [field.strip() for field in line.rstrip("\n").split(" | ")]


def fetched_rows(lines: list[str]) -> list[dict]:
    """One dict for each 'fetched' line: provider, rank, company, symbol, outcome, file (the path under Data downloads, or '' when the line names none). Pure."""
    rows = []
    for line in lines:
        fields = fields_of(line)
        if fields[0] != "fetched" or len(fields) < 6:
            continue
        file_field = fields[7] if len(fields) > 7 and fields[6] == "accepted" else ""
        rows.append({"provider": fields[1], "rank": int(fields[2].split()[1]), "company": fields[3].split()[1], "symbol": fields[4], "outcome": fields[5], "file": file_field})
    return rows


def main() -> int:
    tool = load_price_tool()
    lines = RUN_OUTPUT.read_text(encoding="utf-8").splitlines()
    print(f"output | lines {len(lines)}")
    for line in lines[:2]:
        print(f"first lines | {line}")
    print(f"last line | {lines[-1]}")
    batches = [fields_of(line) for line in lines if line.startswith("fetch | ") and "requests made" in line]
    by_provider = defaultdict(lambda: [0, 0, 0])
    for fields in batches:
        made, accepted = int(fields[2].split()[-1]), int(fields[3].split()[-1])
        by_provider[fields[1]][0] += 1
        by_provider[fields[1]][1] += made
        by_provider[fields[1]][2] += accepted
    for provider, (count, made, accepted) in sorted(by_provider.items()):
        print(f"batches | {provider} | batches {count} | requests made {made} | price files accepted {accepted}")
    print(f"waiting lines | {sum(1 for line in lines if line.startswith('waiting | '))}")
    print(f"stopped lines | {sum(1 for line in lines if line.startswith('stopped | '))}")
    rows = fetched_rows(lines)
    for provider in sorted({row['provider'] for row in rows}):
        mine = [row for row in rows if row["provider"] == provider]
        outcomes = Counter(row["outcome"] for row in mine)
        kinds = Counter()
        sizes = Counter()
        for row in mine:
            if not row["file"]:
                continue
            path = DOWNLOADS / row["file"]
            if not path.is_file():
                kinds["file not on disk"] += 1
                continue
            with open(path, encoding="utf-8", errors="replace") as handle:
                first = handle.read(400)
            kinds[tool.answer_kind(first) if provider == "Alpha Vantage" else tool.tiingo_answer_kind(first)] += 1
            sizes["under 1,000 bytes" if path.stat().st_size < 1000 else "1,000 bytes or more"] += 1
        print(f"fetched | {provider} | lines {len(mine)} | " + " | ".join(f"outcome {key} {value}" for key, value in sorted(outcomes.items())))
        print(f"fetched | {provider} | companies {len({row['company'] for row in mine})} | symbols {len({row['symbol'] for row in mine})} | ranks {min(row['rank'] for row in mine)} to {max(row['rank'] for row in mine)}")
        print(f"files judged again | {provider} | " + " | ".join(f"{key} {value}" for key, value in sorted(kinds.items())) + " | " + " | ".join(f"{key} {value}" for key, value in sorted(sizes.items())))
        empty = sorted(row["symbol"] for row in mine if row["file"] and (DOWNLOADS / row["file"]).is_file() and (tool.answer_kind if provider == "Alpha Vantage" else tool.tiingo_answer_kind)(open(DOWNLOADS / row["file"], encoding="utf-8", errors="replace").read(400)) == "empty")
        print(f"symbols answered with no row of prices | {provider} | {len(empty)} | {', '.join(empty)}")
    print(f"fetched | all providers | lines {len(rows)} | companies {len({row['company'] for row in rows})} | symbols {len({row['symbol'] for row in rows})}")
    log_rows = [line.split("\t") for line in FETCH_LOG.read_text(encoding="utf-8").splitlines()[1:]]
    in_run = [row for row in log_rows if len(row) > 6 and RUN_START <= row[1] <= RUN_END]
    print(f"fetch log | rows between {RUN_START} and {RUN_END} | {len(in_run)} | " + " | ".join(f"{provider} {outcome} {count}" for (provider, outcome), count in sorted(Counter((row[2], row[6]) for row in in_run).items())))
    print(f"fetch log | rows in all | {len(log_rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
