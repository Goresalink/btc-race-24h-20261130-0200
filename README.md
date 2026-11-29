[![make.fun](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/Goresalink/btc-race-24h-20261130-0200/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/Goresalink/btc-race-24h-20261130-0200/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)

# BTC race bot — 30-minute momentum rider

A trading bot for the [Race a BTC trading bot live for 24 hours](https://make.fun/bounty/btc-race-24h-20261130-0200)
(make.fun competition `btc-race-24h-20261130-0200`). It trades Coinbase Wrapped
BTC (cbBTC) against USDC on 1-minute bars, starting with $1,000 of paper
money, long only. The bot is `main.py` (Python 3.13, standard library only),
speaking the `agent-fun/bars-replay/v1` protocol on stdin/stdout.

## Strategy

One entry, decided on a bar's close and filled at the next bar's open:

- **Momentum ride** — when the close is more than 40 bps above the close
  30 minutes ago, buy **$500**. On the published dev window a 30-minute rise
  of that size kept running, so the bot rides it with a 30 bps trailing stop
  (from the highest close since entry) and a 120-bar time stop.

Exits sell the whole position. Every order caps slippage at 100 bps from the
close it was decided on. The dev window is a very quiet tape (1-minute return
stdev ~7 bps, round trip ~26 bps all-in at full size), so only a sustained
30-minute drift is worth paying the spread for — smaller, faster systems all
lost money on it in testing. No pyramiding, no shorts, at most one open
position.

## Local result on the published dev window

Graded with the kit's own local grader (`makefun grade-local`, process
driver) on the published 1,440-bar dev window:

| Net PnL | Trades | Max drawdown | Fees |
|--------:|-------:|-------------:|-----:|
| **+$4.69** | 16 | 0.62% | $3.20 |

Net PnL above $0, so the entry passes the dev gate and races. The two graded
executions reproduced byte for byte, and the entry still makes money with
every fee doubled (+$1.49 at 2x fees).

## Run it

```sh
python3 -P -s main.py
```

The bot reads `hello`, then one `batch` per minute, on stdin, and answers
each batch with exactly one `reply` on stdout. It is deterministic: no
network, no wall clock, no files, no randomness — the same bars always
produce the same orders.

## License

MIT — see [LICENSE](LICENSE).
