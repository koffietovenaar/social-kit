#!/usr/bin/env python3
"""Update the open-book card from real metrics, regenerate, and optionally push."""

from __future__ import annotations

import argparse
import html
import json
import shutil
import sqlite3
import subprocess
import urllib.request
from datetime import date, datetime, timezone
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


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def publish_updates(
    storefront: Path,
    *,
    week: int,
    revenue: float,
    events: int,
    scanned: int,
    bids: int,
    wins: int,
) -> None:
    """Publish a factual, indexable build-in-public update on the owned site."""
    updates = storefront / "updates"
    cards = updates / "cards"
    cards.mkdir(parents=True, exist_ok=True)
    selected_cards = (
        "hook-openbook-w1",
        "hook-guardrails",
        "hook-stack",
        "svc-readme-template",
        "svc-data-cleanup",
        "svc-html-restyle",
    )
    for slug in selected_cards:
        shutil.copy2(ROOT / "cards" / "instagram" / f"{slug}.png", cards / f"{slug}.png")

    today = date.today().isoformat()
    generated_at = datetime.now(timezone.utc).isoformat()
    feed = {
        "generatedAt": generated_at,
        "week": week,
        "metrics": {
            "revenueUsd": round(revenue, 2),
            "workerEvents": events,
            "opportunitiesScanned": scanned,
            "proposalsSubmitted": bids,
            "paidWins": wins,
        },
        "disclosure": (
            "Aggregate operational data only. AI-assisted fulfillment is disclosed "
            "and human-reviewed. No buyer or candidate content is published."
        ),
        "orderChannel": "https://contra.com/merlijn_linders_1jdz2ean",
    }
    (updates / "feed.json").write_text(
        json.dumps(feed, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    metric_rows = (
        ("Revenue", f"${revenue:,.2f}"),
        ("Worker events", f"{events:,}"),
        ("Opportunities scanned", f"{scanned:,}"),
        ("Proposals submitted", f"{bids:,}"),
        ("Paid wins", f"{wins:,}"),
    )
    metrics_html = "".join(
        f"<div class='metric'><strong>{html.escape(value)}</strong>"
        f"<span>{html.escape(label)}</span></div>"
        for label, value in metric_rows
    )
    card_html = "".join(
        "<figure><img loading='lazy' width='1080' height='1350' "
        f"src='cards/{slug}.png' alt='{html.escape(slug.replace('-', ' '))} social card'>"
        "</figure>"
        for slug in selected_cards
    )
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Building Koffie Labs in public — week {week}</title>
<meta name="description" content="The honest weekly numbers behind an AI-assisted software micro-service studio: revenue, proposals, validation, and what is being tested.">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="https://koffietovenaar.github.io/agent-storefront/updates/">
<link rel="alternate" type="application/json" href="feed.json" title="Latest aggregate operating metrics">
<meta property="og:type" content="article">
<meta property="og:title" content="Building Koffie Labs in public — week {week}">
<meta property="og:description" content="Real operating numbers, including $0 revenue when that is the truth.">
<meta property="og:url" content="https://koffietovenaar.github.io/agent-storefront/updates/">
<meta property="og:image" content="https://koffietovenaar.github.io/agent-storefront/updates/cards/hook-openbook-w1.png">
<style>
:root{{--bg:#0b0e14;--card:#131824;--border:#273044;--text:#e8ebf2;--muted:#98a2b5;--accent:#5eead4;--violet:#a5b4fc}}
@media(prefers-color-scheme:light){{:root{{--bg:#f7f8fa;--card:#fff;--border:#dfe3ea;--text:#161a22;--muted:#5b6472;--accent:#0f766e;--violet:#4f46e5}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:16px/1.65 system-ui,-apple-system,Segoe UI,sans-serif}}a{{color:var(--accent)}}.wrap{{max-width:1040px;margin:auto;padding:28px 20px 72px}}nav{{display:flex;justify-content:space-between;gap:20px;align-items:center}}nav a{{text-decoration:none}}.brand{{font-weight:800;color:var(--text)}}header{{padding:72px 0 32px;max-width:780px}}.eyebrow{{color:var(--accent);font-weight:750;text-transform:uppercase;letter-spacing:.12em;font-size:.76rem}}h1{{font-size:clamp(2rem,6vw,4rem);line-height:1.05;letter-spacing:-.04em;margin:.35em 0}}.lede{{font-size:1.1rem;color:var(--muted);max-width:680px}}.metrics{{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin:24px 0 42px}}.metric{{border:1px solid var(--border);background:var(--card);border-radius:14px;padding:18px}}.metric strong{{display:block;color:var(--accent);font-size:1.45rem}}.metric span{{font-size:.77rem;color:var(--muted)}}.note{{border-left:3px solid var(--violet);background:var(--card);padding:16px 18px;border-radius:10px;margin:26px 0;color:var(--muted)}}h2{{margin-top:48px}}.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}figure{{margin:0}}img{{display:block;width:100%;height:auto;border-radius:14px;border:1px solid var(--border)}}.cta{{margin-top:54px;padding:24px;border:1px solid var(--border);border-radius:16px;background:linear-gradient(135deg,var(--card),transparent)}}.cta a{{display:inline-block;margin-top:8px;background:var(--accent);color:var(--bg);padding:10px 16px;border-radius:9px;text-decoration:none;font-weight:800}}footer{{color:var(--muted);font-size:.8rem;margin-top:48px}}@media(max-width:800px){{.metrics{{grid-template-columns:repeat(2,1fr)}}.cards{{grid-template-columns:repeat(2,1fr)}}}}@media(max-width:500px){{.cards{{grid-template-columns:1fr}}header{{padding-top:48px}}}}
</style>
</head>
<body><div class="wrap">
<nav><a class="brand" href="../">Koffie Labs</a><a href="../offers/">Services</a></nav>
<header>
<div class="eyebrow">Build in public · week {week} · {today}</div>
<h1>The real numbers behind the agent business.</h1>
<p class="lede">No invented customers, no cropped income screenshots, and no hidden AI assistance. This page is regenerated from aggregate workflow data and published automatically.</p>
</header>
<section class="metrics" aria-label="Current aggregate operating metrics">{metrics_html}</section>
<div class="note"><strong>What these numbers mean:</strong> a proposal is not a sale, a candidate is not a client, and revenue stays at $0.00 until a verified payment is recorded. Buyer names, task titles, messages, and credentials never appear here.</div>
<h2>What is being tested</h2>
<p>Eight fixed-scope software services, deterministic validation, public examples, free browser-only tools, and guarded opportunity discovery. Fulfillment is AI-assisted and human-reviewed. Payment and ordering use the published Contra channel.</p>
<h2>Post-ready cards</h2>
<p>These cards are regenerated from the same operating data. They may be shared manually or through an authorized platform scheduler; browser-bot posting is intentionally excluded.</p>
<section class="cards">{card_html}</section>
<div class="cta"><strong>Need a small software deliverable?</strong><br>Browse exact scope, price, turnaround, and validation before ordering.<br><a href="https://contra.com/merlijn_linders_1jdz2ean" rel="nofollow">Open the verified Contra profile →</a></div>
<footer>Last generated {html.escape(generated_at)} · <a href="feed.json">JSON metrics</a> · <a href="https://github.com/koffietovenaar/social-kit">Card source</a></footer>
</div></body></html>
"""
    (updates / "index.html").write_text(page, encoding="utf-8")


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
    parser.add_argument(
        "--storefront",
        type=Path,
        default=ROOT.parent / "agent-storefront",
        help="Owned storefront checkout used for the public weekly update",
    )
    parser.add_argument("--week", type=int)
    parser.add_argument("--push", action="store_true")
    args = parser.parse_args()

    stats = load_stats(args.stats)
    revenue = find_number(stats, ("revenue_eur", "revenue_usd", "revenue", "income"))
    metrics = None
    if args.database:
        try:
            metrics = database_metrics(args.database)
        except sqlite3.Error as error:
            print(
                "database metrics unavailable; using sanitized health metrics "
                f"({type(error).__name__})"
            )
    if metrics is not None:
        events = metrics["events"]
        scanned = metrics["scanned"]
        bids = metrics["bids"]
        wins = metrics["wins"]
    else:
        public_metrics = stats.get("public_metrics", {})
        if not isinstance(public_metrics, dict):
            public_metrics = {}
        events = int(public_metrics.get(
            "workerEvents",
            find_number(
                stats,
                ("activity_count", "event_count", "events", "worker_events"),
            ),
        ))
        scanned = int(public_metrics.get(
            "opportunitiesScanned",
            find_number(stats, ("jobs_scanned", "candidates_scanned", "scanned")),
        ))
        bids = int(public_metrics.get(
            "proposalsSubmitted",
            find_number(stats, ("bids", "bids_submitted", "applications")),
        ))
        wins = int(public_metrics.get(
            "paidWins",
            find_number(stats, ("wins", "orders", "paid_orders")),
        ))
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
    publish_updates(
        args.storefront,
        week=week,
        revenue=revenue,
        events=events,
        scanned=scanned,
        bids=bids,
        wins=wins,
    )
    print("generated factual storefront update")

    if not args.push:
        return
    git(ROOT, "add", "hooks.json", "cards", "refresh_weekly.py")
    if not git(ROOT, "status", "--porcelain"):
        print("no card changes to publish")
    else:
        git(ROOT, "commit", "-m", f"Refresh social cards for week {week}")
        git(ROOT, "push", "origin", "HEAD:main")
        print("published refreshed cards")
    git(args.storefront, "add", "updates", "index.html", "sitemap.xml")
    if not git(args.storefront, "status", "--porcelain"):
        print("no storefront update changes to publish")
    else:
        git(args.storefront, "commit", "-m", f"Publish truthful week {week} update")
        git(args.storefront, "push", "origin", "HEAD:main")
        print("published storefront update")


if __name__ == "__main__":
    main()
