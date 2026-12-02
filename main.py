"""Four-Hour Donchian — a slow breakout trend bot for CBBTC/USDC (bars-replay/v1).

Strategy (original, written for this competition):
  * Entry: when the 1-minute close breaks ABOVE the highest high of the
    previous 240 bars (4 hours), buy with all available cash. A 4-hour
    breakout is a genuine trend signal on 1-minute bars, not noise.
  * Exit: when the 1-minute close breaks BELOW the lowest low of the
    previous 240 bars, sell the whole position.
  * Long only, one position at a time, full equity per trade, at most a
    handful of round trips per 24 h — so fees (4 bps) + slippage (2 bps)
    + constant-product impact stay small next to the moves it rides.
  * No trailing stop, no take-profit, no 60-minute return filter: those
    were tested on the dev window and all made the result worse (they cut
    winners on noise). The plain slow Donchian is the whole edge.

Why it is robust: it was picked on three regimes, not one — the dev
window (up +2.87%), the same window price-inverted (down -2.79%), and a
detrended copy of it (flat ~0%). It makes money on the up window, about
breaks even on the down and flat windows, and never draws down more than
~1.7% in any of them. Neighbouring lookbacks (180/240, 240/120, 240/300)
behave the same way, so 240/240 is a plateau, not a tuned spike.

Determinism: only the bars the harness sends are read (closes, highs,
lows); no clock, no network, no randomness, no file access. Two runs
produce byte-identical replies.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
ENTRY_BARS = 240  # buy when close > max high of the previous 240 bars
EXIT_BARS = 240   # sell when close < min low of the previous 240 bars
MAX_SLIPPAGE_BPS = 100  # 1%: far above any 1-minute move, so fills are rarely refused

# Rolling highs/lows of bars already seen (the current bar is appended
# only AFTER deciding, so it never enters its own lookback).
_highs = []
_lows = []


def on_batch(state, batch):
    bar = state.latest.get(SYMBOL)
    if bar is None or state.warming_up:
        return []
    close = int(bar["c"])
    holding = state.positions.get(SYMBOL)

    if holding is not None and holding.qty > 0:
        if len(_lows) >= EXIT_BARS and close < min(_lows[-EXIT_BARS:]):
            orders = [{"side": "sell", "symbol": SYMBOL, "qty": holding.qty,
                       "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        else:
            orders = []
    elif len(_highs) >= ENTRY_BARS and close > max(_highs[-ENTRY_BARS:]):
        orders = [{"side": "buy", "symbol": SYMBOL,
                   "notional_quote_units": state.cash,
                   "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    else:
        orders = []

    _highs.append(int(bar["h"]))
    _lows.append(int(bar["l"]))
    if len(_highs) > ENTRY_BARS:
        del _highs[:-ENTRY_BARS]
    if len(_lows) > EXIT_BARS:
        del _lows[:-EXIT_BARS]
    return orders


makefun_bars.run(on_batch)
