"""CoinGecko data clients.

Two CoinGecko surfaces, both core to this project:

1. GeckoTerminal (CoinGecko's onchain API) -- FREE, no API key required.
   Base: https://api.geckoterminal.com/api/v2
   Used for Solana DEX pools: trending pools, new pools, pool OHLCV/trades.

2. CoinGecko REST API v3 -- used only when COINGECKO_API_KEY is set
   (free Demo key from the user's own CoinGecko account, or the hackathon
   complimentary Analyst key). Enriches tokens with market data.
   Demo keys use header x-cg-demo-api-key, Pro/Analyst keys x-cg-pro-api-key.

No key is ever hard-coded; keys come from the environment only.
"""
import json
import os
import time
import urllib.request

GT_BASE = "https://api.geckoterminal.com/api/v2"
CG_BASE = "https://api.coingecko.com/api/v3"
UA = {"User-Agent": "longtail-radar/0.1 (Superteam Long Tail hackathon prototype)",
      "Accept": "application/json"}


def _get(url, headers=None, retries=2):
    h = dict(UA)
    if headers:
        h.update(headers)
    last = None
    for i in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001 - surface after retries
            last = e
            time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"GET failed: {url}: {last}")


# --- GeckoTerminal (no key) -------------------------------------------------

def solana_trending_pools(page=1):
    return _get(f"{GT_BASE}/networks/solana/trending_pools?page={page}")


def solana_new_pools(page=1):
    return _get(f"{GT_BASE}/networks/solana/new_pools?page={page}")


def pool_info(address):
    return _get(f"{GT_BASE}/networks/solana/pools/{address}")


# --- CoinGecko REST (optional key) ------------------------------------------

def cg_headers():
    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    if not key:
        return None, None
    kind = os.environ.get("COINGECKO_KEY_KIND", "demo").strip().lower()
    if kind == "pro":
        return {"x-cg-pro-api-key": key}, "https://pro-api.coingecko.com/api/v3"
    return {"x-cg-demo-api-key": key}, CG_BASE


def cg_simple_price_solana_tokens(mint_addresses):
    """Market prices for Solana token mints via CoinGecko (needs a key)."""
    headers, base = cg_headers()
    if not headers:
        return None
    ids = ",".join(mint_addresses[:30])
    url = f"{base}/simple/token_price/solana?contract_addresses={ids}&vs_currencies=usd&include_24hr_change=true"
    return _get(url, headers=headers)
