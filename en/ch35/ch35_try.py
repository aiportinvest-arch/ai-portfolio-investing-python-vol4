"""Chapter 35, try it yourself: does bitcoin's risk multiple change when U.S. assets are
counted in Korean won (KRW)?

Standard library only. Reads no file.
(1) One month by hand: (1 + 0.10) x (1 + 0.03) - 1 = 13.3%.
(2) Port of ke8._rm and ke8.rm_diff.
    risk multiple = cov(bitcoin, portfolio) / var(portfolio).
(3) Synthetic data (142 months from normal numbers, not real market data): how
    the sign and size of KRW - USD depend on how the exchange rate moves with
    stocks.
(4) A simple bootstrap interval (B=300, no blocks) for the 5% cell against the
    yardstick 0.5.
"""
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
W8 = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]

# (1) one month by hand
r_usd, f = 0.10, 0.03
print(f"(1) dollar return {r_usd:.0%}, KRW/USD rate +{f:.0%} -> won return "
      f"{(1 + r_usd) * (1 + f) - 1:.1%}")


def mean(x):
    return sum(x) / len(x)


def rm(e, b, c):
    """Port of ke8._rm: portfolio P for each weight, then cov(c, P) / var(P)."""
    out = []
    mc = mean(c)
    for w in W8:
        P = [(1 - w) * (0.6 * ei + 0.4 * bi) + w * ci for ei, bi, ci in zip(e, b, c)]
        mp = mean(P)
        cp = sum((ci - mc) * (pi - mp) for ci, pi in zip(c, P))
        vp = sum((pi - mp) ** 2 for pi in P)
        out.append(cp / vp)
    return out


def rm_diff(e, b, c, f):
    """Port of ke8.rm_diff: convert all three assets by (1 + r)(1 + f) - 1."""
    k = [lambda r, fi=fi: (1 + r) * (1 + fi) - 1 for fi in f]
    ek = [k[i](x) for i, x in enumerate(e)]
    bk = [k[i](x) for i, x in enumerate(b)]
    ck = [k[i](x) for i, x in enumerate(c)]
    usd, krw = rm(e, b, c), rm(ek, bk, ck)
    return usd, krw, [a - u for a, u in zip(krw, usd)]


rng = random.Random(20261008)
N = 142
e = [rng.gauss(0.009, 0.042) for _ in range(N)]
b = [rng.gauss(0.002, 0.015) for _ in range(N)]
c = [0.03 + 1.6 * (ei - 0.009) + rng.gauss(0, 0.20) for ei in e]
noise = [rng.gauss(0, 0.022) for _ in range(N)]

print("\n(2)(3) 142 synthetic months.")
print("      FX change f = beta x (stock shock) + noise (2.2% a month)")
print("      beta < 0: the won weakens when stocks fall (f rises).")
for beta in (0.0, -0.2, -0.4):
    fx = [beta * (ei - 0.009) + ni for ei, ni in zip(e, noise)]
    usd, krw, d = rm_diff(e, b, c, fx)
    print(f"\n  beta = {beta:+.1f}")
    print("    weight  USD mult.  KRW mult.  difference")
    for w, u, k, x in zip(W8, usd, krw, d):
        print(f"   {w * 100:5.1f}%   {u:8.2f}  {k:8.2f}  {x:+7.2f}")

# (4) simple bootstrap interval of the 5% cell (beta = -0.4)
fx = [-0.4 * (ei - 0.009) + ni for ei, ni in zip(e, noise)]
d5 = rm_diff(e, b, c, fx)[2][4]
boot = []
for _ in range(300):
    ix = [rng.randrange(N) for _ in range(N)]
    boot.append(rm_diff([e[i] for i in ix], [b[i] for i in ix],
                        [c[i] for i in ix], [fx[i] for i in ix])[2][4])
boot.sort()
lo, hi = boot[7], boot[292]
inside = "yes" if -0.5 < lo and hi < 0.5 else "no"
print(f"\n(4) beta = -0.4, weight 5%: difference {d5:+.2f}, simple bootstrap"
      f"\n    95% interval [{lo:+.2f}, {hi:+.2f}]")
print(f"    verdict beyond yardstick 0.5? {'yes' if lo >= 0.5 or hi <= -0.5 else 'no'}"
      f"   whole interval inside ±0.5? {inside}")
