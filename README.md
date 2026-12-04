# Long-Tail Radar — a Solana pool-scout agent powered by CoinGecko

**Track:** Superteam Earn "Long Tail" hackathon — *AI Agents with CoinGecko Data*
**Build window:** Built from 1 December 2026 onwards, specifically for this
hackathon (started 4 Dec 2026). It is a new, standalone project — not a reskin
of any earlier work. It is *inspired by* the idea of ranking the long tail of
crypto markets, applied here to live Solana DEX pools.

## What it does

Long-Tail Radar is an autonomous agent that, on each run:

1. Pulls **trending and newly-created Solana DEX pools** from CoinGecko's
   onchain API (GeckoTerminal).
2. Scores every pool with a **transparent, published model** (liquidity,
   24h volume, unique traders, pool age) and attaches **risk flags**
   (thin liquidity, pool < 24h old, one-sided flow, extreme 1h move).
3. Writes a ranked **brief** (`output/brief.md`) and a machine-readable
   `output/radar.json`. **Every figure is traceable** to the CoinGecko API
   fields stored alongside it — the agent invents nothing.

A sample live run (4 Dec 2026) is in `output/sample_brief.md` /
`output/sample_radar.json`: 80 Solana pools scanned, top 15 ranked.

## Screenshots

A live run of the agent (4 Dec 2026, data by CoinGecko):

![Running the radar](docs/screenshot-run.png)

The ranked brief — top 10 of 80 Solana pools scanned, scored by the
transparent model:

![Ranked brief](docs/screenshot-brief.png)

The top pool in detail — every figure traces back to the CoinGecko API
fields stored in `output/radar.json`:

![Top pool detail](docs/screenshot-pool-detail.png)

## How CoinGecko API is used (core, not decoration)

- **GeckoTerminal (CoinGecko onchain API)** — `GET /networks/solana/trending_pools`,
  `GET /networks/solana/new_pools`, `GET /networks/solana/pools/{address}`.
  This is the agent's only data source for pools: prices, reserves, volume,
  transactions and pool creation times all come from CoinGecko.
- **CoinGecko REST API v3 (optional enrichment)** — when `COINGECKO_API_KEY`
  is set, token prices are cross-checked via
  `/simple/token_price/solana`. Works with a free Demo key or the hackathon
  Analyst key.
- Data is attributed to CoinGecko wherever shown, per the CoinGecko
  attribution guide.

## How Solana is used

The agent works entirely on **Solana onchain data**: every pool, token mint,
reserve and trade it processes is a Solana DEX pool (network `solana` in the
CoinGecko onchain API). Pool addresses in the output are Solana addresses a
user can open in any Solana explorer, and the radar's whole purpose —
screening new/trending Solana pools and flagging risks before a user trades —
only exists because of Solana onchain activity.

## Setup (a judge can run this)

Requirements: Python 3.10+, no third-party packages (standard library only).
No API key is needed for the default run.

```bash
git clone <this repo>
cd long-tail-radar
python3 src/radar.py --pages 2 --top 15
# -> output/radar.json and output/brief.md
```

Optional enrichment:

```bash
cp .env.example .env   # add your own CoinGecko key, never commit it
```

## Architecture

```
src/
  coingecko_client.py  CoinGecko clients: GeckoTerminal (no key) + REST (key)
  scoring.py           transparent scoring model + risk flags
  radar.py             agent entry point: collect -> rank -> brief
output/                generated brief + JSON (samples committed)
docs/DEMO_SCRIPT.md    3-minute demo video script / shot list
```

## Roadmap before submission (by 15 Dec 2026, 23:59 UTC)

- [ ] Scheduled daily runs + brief delivery (cron)
- [ ] Token due-diligence memo mode for a single mint (holders/security data
      with the Analyst key's exclusive endpoints)
- [x] Screenshots of a live run for this README (see Screenshots above)
- [ ] Public GitHub repo + demo video (≤3 min) + Superteam Earn submission

## Disclaimer

Research/monitoring tool only. Not financial advice. Data by CoinGecko.
