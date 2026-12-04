# Demo video script (≤ 3 minutes) — Long-Tail Radar

Target: 2:30. Record screen; voice can be the builder's own voice or a
voice-over added later. YouTube/Loom/X link must be viewable by anyone.

1. **0:00–0:20 — Problem.** "Thousands of new Solana pools appear every week.
   Most are thin, one-sided or minutes old. Long-Tail Radar screens them with
   CoinGecko data before you touch them."
2. **0:20–0:50 — Run it live.** Terminal: `python3 src/radar.py --pages 2 --top 15`.
   Show "scanned 79 Solana pools" and the top row.
3. **0:50–1:40 — The brief.** Open `output/brief.md`. Walk one high-score row
   (deep liquidity, broad traders, no flags) and one flagged row (thin
   liquidity / <24h / one-sided). Point at the score breakdown in
   `src/scoring.py` — the model is published, not a black box.
4. **1:40–2:10 — Traceability.** Open `output/radar.json`: every number in the
   brief sits next to the raw CoinGecko fields it came from.
5. **2:10–2:30 — Close.** "CoinGecko data is the product: Solana onchain
   pools in, a grounded ranked brief out. Data by CoinGecko."
