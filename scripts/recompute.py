#!/usr/bin/env python3
"""Rebuilds the results tables from the published signals. Standard library only.

  python3 scripts/recompute.py

One row = one market where the given number of different new wallets had bought the same side within 24 hours.
  price     the last of those wallets' average price for its position (0 to 1)
  payout    what one share of that side paid at resolution (1, 0, or 0.5 if the market was voided;
            "won" below is the average payout, so a voided market counts as half)
  fee_coef  taker fee coefficient: fee per share = fee_coef * price * (1 - price). Measured in each market from
            fees actually paid; the median for that type of market where there was under $20 of taker volume
The copy pays 1 cent more than `price`, plus the taker fee, and holds to resolution.
"""
import collections
import csv
import gzip
import math
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')


def load(name):
    with gzip.open(os.path.join(DATA, name), 'rt', newline='') as f:
        return [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]


def ret(r, slip, fee):
    p = r['price'] + slip
    return r['payout'] / p - 1 - (r['fee_coef'] * (1 - p) if fee else 0)


def mean_ci(rows, slip=0.01, fee=True):
    """Average return per dollar and its 95% range; all markets of one event count as one observation."""
    g = collections.defaultdict(lambda: [0.0, 0])
    for r in rows:
        e = g[r['event']]
        e[0] += ret(r, slip, fee)
        e[1] += 1
    n = len(rows)
    m = sum(e[0] for e in g.values()) / n
    k = len(g)
    se = math.sqrt(sum((s - m * c) ** 2 for s, c in g.values()) * k / (k - 1)) / n
    return 100 * m, 100 * (m - 1.96 * se), 100 * (m + 1.96 * se)


def fmt(x):
    return '%+5.1f%% [%+5.1f to %+5.1f]' % x


def table(title, rows, extra=False):
    print('\n' + title)
    for k in range(1, 7):
        q = [r for r in rows if r['new_wallets'] == k]
        if not q:
            continue
        line = '  %d  markets %7d  won %4.1f%%  avg price %4.1fc  after costs %s' % (
            k, len(q), 100 * sum(r['payout'] for r in q) / len(q), 100 * sum(r['price'] for r in q) / len(q), fmt(mean_ci(q)))
        if extra:
            line += '  | their price, fee only %s  | their price, no costs %s' % (fmt(mean_ci(q, 0, True)), fmt(mean_ci(q, 0, False)))
        print(line)


if __name__ == '__main__':
    S = load('signals.csv.gz')
    table('All markets (new wallets on the same side)', S, extra=True)
    table('Signals before October 24, 2026', [r for r in S if not r['later_period']])
    table('Signals from October 24, 2026 (data the first run never saw)', [r for r in S if r['later_period']])
    table('Without wallets that had already made more than 100 buys', load('signals_without_busy_wallets.csv.gz'))
