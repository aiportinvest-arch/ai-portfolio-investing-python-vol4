"""Chapter 16, try it: (1) autocorrelation of returns and absolute returns,
(2) chance level of year-to-year rank correlation, (3) walk-forward choices.

Standard library only. [1]-[3] use synthetic (random) data, not performance.
Only [4] copies saved results of the main book.
"""

import math
import random
import statistics as st
import sys

sys.stdout.reconfigure(encoding="utf-8")  # UTF-8 output with -I too


def ac1(x):
    m = st.mean(x)
    d = [v - m for v in x]
    return sum(a * b for a, b in zip(d[1:], d[:-1])) / sum(v * v for v in d)


def ranks(a):
    order = sorted(range(len(a)), key=lambda i: a[i])
    r = [0.0] * len(a)
    for k, i in enumerate(order):
        r[i] = k + 1.0
    return r


def pearson(x, y):
    mx, my = st.mean(x), st.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def spearman_next(a):
    """As rank_persist: rank correlation of a[:-1], a[1:] (no ties)."""
    return pearson(ranks(a[:-1]), ranks(a[1:]))


def garch_path(n, rng, a=0.15, b=0.80, s=0.20):
    """Synthetic monthly returns with volatility clustering (GARCH(1,1)-like)."""
    w = s * s * (1 - a - b)
    h, out = s * s, []
    for _ in range(n):
        r = math.sqrt(h) * rng.gauss(0, 1)
        out.append(r)
        h = w + a * r * r + b * h
    return out


def mv_weight(base, c):
    mb, mc = st.mean(base), st.mean(c)
    vb, vc = st.variance(base), st.variance(c)
    cv = sum((x - mb) * (y - mc) for x, y in zip(base, c)) / (len(base) - 1)
    return (vb - cv) / (vb + vc - 2 * cv)


def main():
    rng = random.Random(16)
    print("[1] Synthetic 142 months: lag-1 autocorrelation (mean of 200 paths)")
    for nm, kw in (("constant vol", {"a": 0.0, "b": 0.0}), ("clustered vol", {})):
        r1, r2 = [], []
        for _ in range(200):
            x = garch_path(142, rng, **kw)
            r1.append(ac1(x))
            r2.append(ac1([abs(v) for v in x]))
        print(f"    {nm:13s}: return {st.mean(r1):+.3f}, absolute {st.mean(r2):+.3f}"
              f" (absolute, path range {min(r2):+.2f}~{max(r2):+.2f})")

    print("\n[2] 11 periods, 10 adjacent pairs: how large by chance?")
    sims = []
    for _ in range(20000):
        v = list(range(11))
        rng.shuffle(v)
        sims.append(spearman_next(v))
    sims.sort()
    print(f"    11 values shuffled: 95th pct {sims[18999]:.3f}, 97.5th pct {sims[19499]:.3f}")
    ind = []
    for _ in range(20000):
        x = [rng.random() for _ in range(10)]
        y = [rng.random() for _ in range(10)]
        ind.append(pearson(ranks(x), ranks(y)))
    ind.sort()
    print(f"    10 independent pairs (usual table): 97.5th pct {ind[19499]:.3f}")

    print("\n[3] Synthetic walk-forward: 36-month min-variance weight, clipped 0-15%")
    sb, sc, rho = 0.027, 0.21, 0.31          # monthly vols (60/40, coin), corr; made up
    base, coin = [], []
    for _ in range(142):
        z1, z2 = rng.gauss(0, 1), rng.gauss(0, 1)
        base.append(0.005 + sb * z1)
        coin.append(0.03 + sc * (rho * z1 + math.sqrt(1 - rho * rho) * z2))
    zero = 0
    for t in range(36, 142, 12):
        m = mv_weight(base[t - 36:t], coin[t - 36:t])
        w = min(max(m, 0.0), 0.15)
        zero += w == 0
        print(f"    decision month {t:3d}: window min-var {m * 100:+6.2f}% -> chosen {w * 100:.2f}%")
    print(f"    decisions clipped to 0: {zero} / {len(range(36, 142, 12))}")

    print("\n[4] Saved results of the main book")
    print("    monthly autocorrelation BTC return +0.158 [-0.027, +0.343], BTC abs +0.071,"
          " ETH return +0.266, ETH abs +0.293 (all label 0)")
    print("    rank persistence (volatility) 0.430, return -0.164 (10 pairs)")
    print("    walk-forward: 0 in 9 of 10 decisions, largest weight 0.53%")
    print("    out-of-sample Sharpe gap MV +0.007 [-0.028, +0.041], F5 +0.113 [-0.212, +0.438]")


if __name__ == "__main__":
    main()
