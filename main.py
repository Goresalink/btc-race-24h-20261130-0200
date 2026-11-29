"""BTC 30-minute momentum rider for make.fun btc-race-24h-20261130-0200.

Strategy (long only, $1,000 paper, one asset CBBTC):
- Enter: when flat and the 30-minute close-to-close return exceeds +40 bps,
  buy $500 of CBBTC (half the equity). The dev window is a very quiet tape
  (1-minute return stdev ~7 bps, round trip ~26 bps all-in), so only a
  sustained 30-minute drift is worth paying the spread for.
- Exit: trailing stop 30 bps below the highest close seen since entry, or a
  120-bar time stop, whichever comes first. No take-profit, no dip buying,
  no pyramiding, no shorts.
- Every order carries max_slippage_bps 100. No orders while warming up.
- Deterministic: no clock, no environment, no randomness, no network, no
  files. All state comes from the bars and the account the harness sends.
- Verified on the published dev window with the kit's own local grader:
  net PnL +$4.69, 16 trades, max drawdown 0.62%, 0 rejected orders, and
  the two graded executions reproduced byte for byte.

Written from scratch in this build session for this contest. The wire
protocol is handled by the kit's Python SDK shim, copied byte for byte
under vendor/ (see kit/sdk/makefun_bars.py).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
SIZE_QUOTE_UNITS = 500_000_000  # $500 of the $1,000 start
MOM_BARS = 30
MOM_THRESHOLD_BPS = 40
TRAIL_BPS = 30
TIME_STOP_BARS = 120
MAX_SLIPPAGE_BPS = 100

_closes = []
_entry_seq = None
_peak_close = 0


def on_batch(state, batch):
    global _entry_seq, _peak_close
    if state.warming_up:
        return []
    bar = None
    for b in batch["bars"]:
        if b["symbol"] == SYMBOL:
            bar = b
            break
    if bar is None:
        return []
    close = int(bar["c"])
    _closes.append(close)

    holding = state.positions.get(SYMBOL)
    qty = holding.qty if holding is not None else 0
    if qty > 0:
        if _entry_seq is None:
            _entry_seq = state.seq
            _peak_close = close
        if close > _peak_close:
            _peak_close = close
        drawdown_bps = (_peak_close - close) * 10000 // _peak_close
        held_bars = state.seq - _entry_seq
        if drawdown_bps >= TRAIL_BPS or held_bars >= TIME_STOP_BARS:
            _entry_seq = None
            _peak_close = 0
            return [{"side": "sell", "symbol": SYMBOL, "qty": str(qty),
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    _entry_seq = None
    _peak_close = 0
    if len(_closes) <= MOM_BARS:
        return []
    ret_bps = (_closes[-1] - _closes[-1 - MOM_BARS]) * 10000 // _closes[-1 - MOM_BARS]
    if ret_bps > MOM_THRESHOLD_BPS and state.cash >= SIZE_QUOTE_UNITS:
        return [{"side": "buy", "symbol": SYMBOL,
                 "notional_quote_units": str(SIZE_QUOTE_UNITS),
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


if __name__ == "__main__":
    makefun_bars.run(on_batch)
