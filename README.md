[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/real-aminmaghfuri/btc-race-realmcfury/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/real-aminmaghfuri/btc-race-realmcfury/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

# Four-Hour Donchian — BTC trading bot for make.fun

Entry for [Race a BTC trading bot live for 24 hours](https://make.fun/bounty/btc-race-24h-20261201-1800) (`btc-race-24h-20261201-1800`), account @real-mcfury.

## Strategy

A slow Donchian breakout system on 1-minute cbBTC/USDC bars:

- **Entry:** the 1-minute close breaks above the highest high of the previous 240 bars (4 hours) → buy with all available cash.
- **Exit:** the 1-minute close breaks below the lowest low of the previous 240 bars → sell the whole position.
- Long only, one position at a time, full equity per trade, a handful of round trips per 24 h at most.

No trailing stop, no take-profit, no short-horizon return filter — all three were tested on the dev window and made the result worse (they cut winners on 1-minute noise). The plain slow Donchian is the whole edge: a 4-hour breakout is a genuine trend signal, and the few, large moves it rides dwarf the ~20 bps round-trip cost (4 bps fee + 2 bps slippage + constant-product impact).

## Results (dev window, 1,440 bars, 2026-11-30 18:00Z – 2026-12-01 18:00Z)

Official kit grade (`grade-local --driver process`):

| metric | value |
|---|---|
| net PnL | **+$26.99** (gate: > $0 — passes) |
| return | +2.70% |
| trades | 2 (one round trip: buy bar 241 @ $59,035 → sell bar 1175 @ $60,677) |
| max drawdown | 1.22% |
| fees | $0.81 |

For comparison on the same window: buy-and-hold +$25.26, EMA(8)/EMA(21) cross −$107.37, momentum +$29.67, RSI-Bollinger −$14.90, ADX-momentum −$40.00.

## Robustness (why 240/240, not a tuned spike)

The parameters were chosen on three regimes, not one:

| regime | PnL | trades | max DD |
|---|---|---|---|
| dev window (up +2.87%) | +$26.99 | 2 | 1.22% |
| price-inverted copy (down −2.79%) | +$1.41 | 1 | 1.66% |
| detrended copy (flat ~0%) | −$0.30 | 4 | 1.62% |

Neighbouring lookbacks (180/240, 240/120, 240/300) behave the same way, so 240/240 sits on a plateau. The bot stays roughly flat in down and flat markets and rides the trend in up markets — the profile you want for an unseen 24-hour race window.

## Files

- `main.py` — the bot (Python 3.13, standard library only).
- `vendor/makefun_bars.py` — the kit's Python protocol shim, copied byte-identical (excluded from authorship counts).
- `LICENSE` — MIT.

## Determinism

The bot reads only the bars the harness sends (closes, highs, lows). No clock, no network, no randomness, no file access. Two runs produce byte-identical action logs (verified by the kit's own double-run in `grade-local`).

## Race

The dev window decides only who races: an entry qualifies for the live race only if its latest dev grade ended with a net PnL above $0 after every fee, slippage and price impact. The live race starts 15 minutes after the deadline (18:15Z, i.e. 01:15 WIB on 3 December 2026) and runs for 24 hours over 1,440 fresh 1-minute bars that nobody — organisers included — has seen when entries close. Ranking and prizes come from the net PnL on that race window alone; the dev result never counts toward them.
