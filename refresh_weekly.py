#!/usr/bin/env python3
"""Update the open-book card from real metrics, regenerate, and optionally push."""

from __future__ import annotations

import argparse
import json
import sqlite3
import subprocess
import urllib.request
from datetime import date
from pathlib import Path

from make_cards import generate

ROOT = Path(__file__).resolve().parent
HOOKS = ROOT / "hooks.json"


def load_stats(source: str) -> dict:
    if source.startswith(("http://", "https://")):
        request = urllib.request.Request(
            source,
            headers={"User-Agent": "koffietovenaar-social-kit/1.0"},
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    with Path(source).open(encoding="utf-8") as handle:
        return json.load(handle)


def find_number(data: object, names: tuple[str, ...], default: float = 0) -> float:
    if isinstance(data, dict):
        for name in names:
            value = data.get(name)
            if isinstance(value, (int, float)):
                return value
        for value in data.values():
            found = find_number(value, names, float("nan"))
            if found == found:
                return found
    elif isinstance(data, list):
        for value in data:
            found = find_number(value, names, float("nan"))
            if found == found:
                return found
    return default


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(ROOT), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def database_metrics(path: Path) -> dict[str, int]:
    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        events = connection.execute("select count(*) from activity").fetchone()[0]
        scanned = connection.execute(
            """
            select count(*) from activity
            where kind in ('job_filtered', 'opire_candidate_scan', 'algora_candidate_scan')
            """
        ).fetchone()[0]
        bids = connection.execute(
            "select count(*) from activity where kind='bid_created'"
        ).fetchone()[0]
        outcome_wins = connection.execute(
            "select count(*) from outcomes where gross_amount > 0"
        ).fetchone()[0]
        revenue_wins = connection.execute(
            "select count(*) from finance where kind='revenue' and amount > 0"
        ).fetchone()[0]
        return {
            "events": int(events),
            "scanned": int(scanned),
            "bids": int(bids),
            "wins": int(max(outcome_wins, revenue_wins)),
        }
    finally:
        connection.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stats", required=True, help="Dashboard JSON URL or file")
    parser.add_argument("--database", type=Path, help="Read-only business SQLite DB")
    parser.add_argument("--week", type=int)
    parser.add_argument("--push", action="store_true")
    args = parser.parse_args()

    stats = load_stats(args.stats)
    revenue = find_number(stats, ("revenue_eur", "revenue_usd", "revenue", "income"))
    if args.database:
        metrics = database_metrics(args.database)
        events = metrics["events"]
        scanned = metrics["scanned"]
        bids = metrics["bids"]
        wins = metrics["wins"]
    else:
        events = int(
            find_number(
                stats,
                ("activity_count", "event_count", "events", "worker_events"),
            )
        )
        scanned = int(
            find_number(stats, ("jobs_scanned", "candidates_scanned", "scanned"))
        )
        bids = int(find_number(stats, ("bids", "bids_submitted", "applications")))
        wins = int(find_number(stats, ("wins", "orders", "paid_orders")))
    week = args.week or max(1, (date.today() - date(2026, 7, 21)).days // 7 + 1)

    with HOOKS.open(encoding="utf-8") as handle:
        hooks = json.load(handle)
    open_book = next(item for item in hooks if item["slug"] == "hook-openbook-w1")
    open_book["head"] = (
        "I put 15 AI agents to work running a real business. "
        f"Current revenue: ${revenue:,.2f}"
    )
    open_book["body"] = (
        "Everyone posts fake AI-money screenshots. I'm posting the real dashboard "
        "instead.\n\n"
        f"{events:,} logged worker events. {scanned:,} jobs scanned. "
        f"{bids:,} bids. {wins:,} wins so far.\n\n"
        "The bottleneck isn't the AI - it's distribution. Following along as we "
        "fix exactly that, in public, one week at a time."
    )
    open_book["badge"] = f"BUILD IN PUBLIC - WEEK {week}"
    HOOKS.write_text(json.dumps(hooks, indent=2) + "\n", encoding="utf-8")

    count = generate()
    print(f"refreshed real metrics and generated {count} cards")

    if not args.push:
        return
    git("add", "hooks.json", "cards")
    if not git("status", "--porcelain"):
        print("no card changes to publish")
        return
    git("commit", "-m", f"Refresh social cards for week {week}")
    git("push", "origin", "HEAD:main")
    print("published refreshed cards")


if __name__ == "__main__":
    main()
