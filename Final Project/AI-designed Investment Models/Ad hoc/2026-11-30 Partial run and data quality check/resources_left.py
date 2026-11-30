#!/usr/bin/env python3
"""What is left for a run of the data collection pipeline, printed from the files and the system: no request is made.

Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 18:43 (decision record, entry 451: "Check if there are enough resources left to do a partial run of the data collection pipeline.").
It is a one-off of the folder `Ad hoc/2026-11-30 Partial run and data quality check/` and changes no file of the pipeline.

What it prints, one kind of resource after the other:
  time       the computer's clock, and the hours until the run of 2026-12-01 at 16:00 (decision record, entries 431 and 433)
  disk       free bytes of the disk that holds the variant, and what the download gate keeps free (its RESERVE_FREE_BYTES)
  memory     the kernel's figure MemAvailable
  loops      processes whose command line holds "price_collection.py collect" (a second loop must not start), and whether a file named STOP lies in the tables' folder
  requests   for each price provider what the price tool's own function `allowance` says is left now, computed from the tool's fetch log:
             different symbols this month on each of the three clocks, requests in the last hour, requests in the last 24 hours;
             and the moment from which the tool's own count allows a request for a new symbol again
  stage 12   how many files of the list of economy series are on disk and how many are missing (the program's own command list)
  on disk    the price files and the companies that the price table holds

The plan under which the AI works has usage limits of its own; they are read with the app's tool and stand in the note of this folder, not here.

Run from the variant folder:  python -I -B "Ad hoc/2026-11-30 Partial run and data quality check/resources_left.py"
Bounds: the fetch log has one line for each request (some hundreds); the list of economy files has some hundreds of lines; nothing else is read whole. Output: labels and data only.
"""
from __future__ import annotations

import importlib.util
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
TOOLS = PROJECT / "General tools"
RUN_START = "2026-12-01 16:00:00"
RUN_HOURS = 8.0


def load(path: Path, name: str):
    """A program of the variant as a module; its own main is not run."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def local(moment: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(moment))


def first_moment_with_room(now: float, moments: list[float], window_seconds: float, limit: int) -> float:
    """The first moment from `now` on at which fewer than `limit` of the given request moments lie inside the last `window_seconds`. Pure.

    A request made at the moment m stops counting at m + window_seconds. With k requests inside the window now, room for one more opens when the (k - limit + 1)-th oldest of them has left."""
    inside = sorted(moment for moment in moments if now - moment < window_seconds)
    if len(inside) < limit:
        return now
    return inside[len(inside) - limit] + window_seconds


def loops_running() -> int:
    """Processes, other than this one, whose command line holds both words of the loop's command. Reads /proc; a process that ends while it is read is passed over."""
    count = 0
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit() or int(entry.name) == __import__("os").getpid():
            continue
        try:
            words = (entry / "cmdline").read_bytes().split(b"\0")
        except OSError:
            continue
        if any(word.endswith(b"price_collection.py") for word in words) and b"collect" in words:
            count += 1
    return count


def main() -> int:
    now = time.time()
    run_start = time.mktime(time.strptime(RUN_START, "%Y-%m-%d %H:%M:%S"))
    print(f"time | now {local(now)} | utc offset hours {-time.timezone / 3600:+.0f} | the run of the student's decision starts {RUN_START} | hours until then {(run_start - now) / 3600:.2f}")

    usage = shutil.disk_usage(PROJECT)
    gate = load(TOOLS / "download_gate.py", "download_gate")
    print(f"disk | free bytes {usage.free} | free GiB {usage.free / 1024 ** 3:.1f} | the gate keeps free {gate.RESERVE_FREE_BYTES} bytes ({gate.RESERVE_FREE_BYTES / 1024 ** 3:.0f} GiB) | room above the reserve GiB {(usage.free - gate.RESERVE_FREE_BYTES) / 1024 ** 3:.1f}")

    available = next((int(line.split()[1]) for line in Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemAvailable:")), None)
    print(f"memory | MemAvailable MiB {available // 1024 if available is not None else 'not read'} | the cap under which the project's programs run MiB {4000000 // 1024}")

    tool = load(TOOLS / "price_collection.py", "price_collection")
    stop_file = tool.OUT / "STOP"
    print(f"loops | processes running the loop {loops_running()} | file named STOP in the tables' folder {'yes' if stop_file.exists() else 'no'}")

    for provider, limits in tool.LIMITS.items():
        history = tool.request_history(provider)
        left = tool.allowance(now, history, limits)
        by_clock = tool.symbols_by_clock(now, history)
        clocks = "; ".join(f"clock UTC{offset:+d}: month {tool.month_label(now, offset)}, symbols asked for {count}, next month begins {local(tool.next_month_start(now, offset))}" for offset, count in sorted(by_clock.items(), reverse=True))
        print(f"requests | {provider} | limits (symbols a month, requests an hour, requests a day) {limits} | requests in the log {len(history)} | "
              f"left: new symbols this month {left['new symbols this month']} | requests this hour {left['requests this hour']} | requests in 24 hours {left['requests today']} | requests now {left['requests now']}")
        if limits[0] is not None:
            print(f"requests | {provider} | by clock | {clocks}")
        moments = [moment for moment, _symbol, _answered in history]
        opens = now
        reasons = []
        if limits[0] is not None and left["new symbols this month"] < 1:
            month_opens = max(tool.next_month_start(now, offset) for offset, count in by_clock.items() if count >= limits[0])
            opens, reasons = max(opens, month_opens), reasons + [f"the month's symbols are used up on a clock until {local(month_opens)}"]
        if limits[1] is not None:
            hour_opens = first_moment_with_room(now, moments, 3600.0, limits[1])
            if hour_opens > now:
                reasons.append(f"the hour's requests until {local(hour_opens)}")
            opens = max(opens, hour_opens)
        if limits[2] is not None:
            day_opens = first_moment_with_room(now, moments, 86400.0, limits[2])
            if day_opens > now:
                reasons.append(f"the requests of 24 hours until {local(day_opens)}")
            opens = max(opens, day_opens)
        print(f"requests | {provider} | a request for a new symbol is possible by the tool's count from {local(opens) if opens > now else 'now'} | hours from now {(opens - now) / 3600:.2f} | what binds: {'; '.join(reasons) if reasons else 'nothing'}")

    listing = subprocess.run([sys.executable, "-I", "-B", str(TOOLS / "fetch_economy_series.py"), "list"], capture_output=True, text=True, timeout=300)
    firsts = [line.split(" | ", 1)[0] for line in listing.stdout.splitlines() if " | " in line]
    counts = {word: firsts.count(word) for word in sorted(set(firsts))}
    print(f"stage 12 | lines of the list of economy files by their first word {counts} | exit code {listing.returncode}")

    price_files = sum(1 for folder in ("Tiingo", "Alpha Vantage") for path in (tool.DOWNLOADS / folder).glob("monthly prices *.csv"))
    print(f"on disk | price files {price_files}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
