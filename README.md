# Polymarket new wallets: does copying them make money?

**December 2026.** Research by the [OrcaLayer](https://orcalayer.com/?utm_source=github&utm_medium=readme&utm_campaign=new-wallets) team using Polymarket trades.
Write-up: [Polymarket New Wallets: Does Copying Them Make Money?](https://orcalayer.com/blog/polymarket-new-wallets-copy-trading?utm_source=github&utm_medium=readme&utm_campaign=new-wallets&utm_content=article)

We took every wallet in our index that made its first Polymarket trade between September 1 and November 26, 2026 (162,791 wallets),
and followed the positions of $10 or more it opened in its first 72 hours. Then we tested a simple rule: when several different new
wallets have bought the same side of a market within 24 hours of the first one, buy that side too and hold it to resolution.

**Copying them lost money after costs, whether we waited for one new wallet or for six.**

## Results

| New wallets we waited for | Markets | Average price the last wallet paid | How often that side won | Return after costs | 95% range |
|---|---|---|---|---|---|
| 1 | 161,441 | 53.3 cents | 52.5% | -6.5% | -7.1% to -6.0% |
| 2 | 71,190 | 53.6 cents | 53.1% | -6.2% | -6.9% to -5.5% |
| 3 | 47,045 | 54.2 cents | 54.1% | -5.7% | -6.6% to -4.8% |
| 4 | 35,973 | 55.3 cents | 55.2% | -5.8% | -6.8% to -4.8% |
| 5 | 28,723 | 56.5 cents | 56.6% | -5.3% | -6.4% to -4.2% |
| 6 | 23,020 | 57.5 cents | 58.4% | -3.3% | -4.6% to -2.1% |

Costs: an entry 1 cent above the last wallet's average price, plus the taker fee. Only copies between 15 and 85 cents are included.
Rows overlap: the same market can appear in several of them. The 95% range counts all markets of one event as a single observation.

## Rebuild the tables

    python3 scripts/recompute.py

Standard library only. It prints the table above, the split before and from October 24, and the version without busy wallets.

## Data

- `data/signals.csv.gz`: one row per market and number of new wallets.
  - `new_wallets`: how many different new wallets were on the side (1 to 6)
  - `later_period`: 1 if the signal came on or after October 24, 2026 (UTC)
  - `event`: a random number for the Polymarket event, used to group related markets
  - `price`: the last wallet's average price
  - `payout`: what one share paid at resolution (1, 0, or 0.5 for a voided market, so a voided market counts as half a win)
  - `fee_coef`: taker fee per share = `fee_coef` × price × (1 - price), measured in each market from fees actually paid; the median for
    that type of market where there was under $20 of taker volume
- `data/by_market_type.csv`: totals for sports and esports, and for markets outside sports and short crypto rounds.
- `data/signals_without_busy_wallets.csv.gz`: the same test without wallets that had already made more than 100 purchase fills.
- `data/signal_counts.csv`: how many markets reached each number of new wallets, at any price.

There are no wallet addresses, market names or timestamps, by design: together with prices they would point to individual wallets.

## Limits

- The 1 cent worse entry is an assumption, not a recorded fill.
- Positions are held to resolution. Selling early was not tested.
- One person can run several wallets. Bots are included.
- Most of the data is from before the November 20 fee change.
- The data ends before new Polymarket markets moved to Protocol V2.

## License

[CC BY 4.0](LICENSE). Please credit OrcaLayer and link to the write-up. This is research, not financial advice.
