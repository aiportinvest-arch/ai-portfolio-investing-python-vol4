"""Chapter 36, try it yourself: how much does bitcoin's volatility change when counted
in a local currency?

Standard library only. Reads no file.
(1) One month in yen by hand: (1 + 0.10) x (1 - 0.02) - 1 = 7.8%.
(2) ke8.vol_diff ported for one currency:
    (yearly volatility in local currency - in dollars).
(3) Synthetic data (125 months from normal numbers, not real market data):
    change the correlation between bitcoin and the exchange-rate change, and the
    size of the exchange-rate swings.
(4) Compare with sd_local^2 = sd_b^2 + sd_f^2 + 2 rho sd_b sd_f.
"""
import math
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")

print(f"(1) dollar +10%, yen 2% stronger (JPY/USD -2%) -> yen return"
      f" {(1.10) * (1 - 0.02) - 1:.1%}")


def sd(x):
    m = sum(x) / len(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def vol_diff1(b, f):
    """ke8.vol_diff for one currency. b, f: monthly returns and FX changes."""
    local = [(1 + bi) * (1 + fi) - 1 for bi, fi in zip(b, f)]
    return (sd(local) - sd(b)) * math.sqrt(12.0)


rng = random.Random(20261008)
N = 125
z1 = [rng.gauss(0, 1) for _ in range(N)]
z2 = [rng.gauss(0, 1) for _ in range(N)]
b = [0.04 + 0.21 * z for z in z1]
print(f"\n(2)(3) 125 synthetic months, bitcoin yearly volatility in dollars"
      f" {sd(b) * math.sqrt(12):.1%}")
print("   FX monthly sd  corr.  difference (points)  approx.")
for sf in (0.025, 0.10):
    for rho in (-0.4, -0.2, 0.0, 0.2, 0.4):
        f = [sf * (rho * a + math.sqrt(1 - rho * rho) * c) for a, c in zip(z1, z2)]
        d = vol_diff1(b, f) * 100
        sb, s_f = sd(b), sd(f)
        r = sum((x - sum(b) / N) * (y - sum(f) / N)
                for x, y in zip(b, f)) / (N - 1) / sb / s_f
        approx = (math.sqrt(sb * sb + s_f * s_f + 2 * r * sb * s_f)
                  - sb) * math.sqrt(12) * 100
        print(f"   {sf:6.1%}       {rho:+.1f}   {d:+7.2f}              {approx:+7.2f}")
print("   the yardstick is ±2 points")
