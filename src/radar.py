#!/usr/bin/env python3
"""Long-Tail Radar -- an AI agent that scans the long tail of Solana DEX
pools using CoinGecko's onchain data (GeckoTerminal), ranks them with a
transparent scoring model, flags risks, and writes a grounded brief in
which every figure is traceable to the CoinGecko API response behind it.

Usage:
    python3 src/radar.py [--pages 2] [--top 15] [--out output/]

Data: CoinGecko (GeckoTerminal onchain API, network=solana). Free, no key.
If COINGECKO_API_KEY is set, rows are enriched with CoinGecko REST prices.
Solana use: the agent works entirely on Solana onchain DEX data -- pool
addresses, token mints, reserves and trades on Solana DEXes.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coingecko_client as cg  # noqa: E402
from scoring import pool_age_hours, score_pool, _f  # noqa: E402

SOURCE = "CoinGecko onchain API (GeckoTerminal), network=solana"


def collect(pages):
    pools = {}
    for p in range(1, pages + 1):
        for fetch in (cg.solana_trending_pools, cg.solana_new_pools):
            data = fetch(page=p)
            for row in data.get("data", []):
                pools[row["attributes"]["address"]] = row
    return list(pools.values())


def rank(rows, top):
    now = datetime.now(timezone.utc)
    ranked = []
    for row in rows:
        a = row["attributes"]
        age = pool_age_hours(a.get("pool_created_at"), now)
        score, flags = score_pool(a, age)
        ranked.append({
            "pool_address": a.get("address"),
            "name": a.get("name"),
            "score": score,
            "risk_flags": flags,
            "age_hours": round(age, 1) if age is not None else None,
            "reserve_usd": _f(a.get("reserve_in_usd")),
            "volume_h24_usd": _f((a.get("volume_usd") or {}).get("h24")),
            "price_change_h24_pct": _f((a.get("price_change_percentage") or {}).get("h24")),
            "unique_traders_h24": _f(((a.get("transactions") or {}).get("h24") or {}).get("unique_traders")),
            "source": SOURCE,
        })
    ranked.sort(key=lambda r: r["score"], reverse=True)
    return ranked[:top]


def brief(ranked, when):
    lines = [
        "# Long-Tail Radar — Solana pool brief",
        "",
        f"Generated: {when}  ",
        f"Data source: {SOURCE}. Every figure below comes from that API response; "
        "see radar.json for the raw fields behind each row.",
        "",
        "| # | Pool | Score | Liquidity (USD) | Vol 24h (USD) | Δ24h % | Traders 24h | Age (h) | Risk flags |",
        "|---|------|-------|----------------:|--------------:|-------:|------------:|--------:|------------|",
    ]
    for i, r in enumerate(ranked, 1):
        lines.append(
            f"| {i} | {r['name']} | {r['score']} | {r['reserve_usd']:,.0f} | "
            f"{r['volume_h24_usd']:,.0f} | {r['price_change_h24_pct']:.1f} | "
            f"{r['unique_traders_h24']:,.0f} | {r['age_hours']} | "
            f"{', '.join(r['risk_flags']) or '—'} |")
    lines += ["", "Data by CoinGecko (GeckoTerminal onchain API). Not financial advice."]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=2)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "output"))
    args = ap.parse_args()
    rows = collect(args.pages)
    ranked = rank(rows, args.top)
    when = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "radar.json"), "w") as f:
        json.dump({"generated_at": when, "source": SOURCE, "pools_scanned": len(rows),
                   "ranked": ranked}, f, indent=2)
    with open(os.path.join(args.out, "brief.md"), "w") as f:
        f.write(brief(ranked, when))
    print(f"scanned {len(rows)} Solana pools, wrote top {len(ranked)} to {args.out}/radar.json and brief.md")
    if ranked:
        print(f"top: {ranked[0]['name']} score={ranked[0]['score']} reserve=${ranked[0]['reserve_usd']:,.0f}")


if __name__ == "__main__":
    main()
