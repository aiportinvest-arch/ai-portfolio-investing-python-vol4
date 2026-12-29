"""Chapter 15, try it: from three numbers (60/40 volatility, bitcoin
volatility, correlation) compute volatility change and min-variance weight.

Standard library only. In [1]-[3] the three numbers are saved results of the
main book. [4] uses synthetic (normal) data: sampling error over 142 months.
"""

import math
import random
import statistics as st
import sys

sys.stdout.reconfigure(encoding="utf-8")  # UTF-8 output with -I too

SB, SC, RHO = 0.0934, 0.7191, 0.3094      # 60/40 vol, bitcoin vol, correlation
W8 = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]


def port_vol(w, sb=SB, sc=SC, rho=RHO):
    """Yearly volatility of (1-w)*60/40 + w*bitcoin (monthly rebalanced)."""
    v = (1 - w) ** 2 * sb ** 2 + w ** 2 * sc ** 2 + 2 * w * (1 - w) * rho * sb * sc
    return math.sqrt(v)


def mv_weight(sb=SB, sc=SC, rho=RHO):
    cv = rho * sb * sc
    return (sb ** 2 - cv) / (sb ** 2 + sc ** 2 - 2 * cv)


def corr(x, y):
    mx, my = st.mean(x), st.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def main():
    print(f"[1] Three numbers: sd(60/40) {SB}, sd(bitcoin) {SC} ({SC / SB:.2f}x), corr {RHO}")
    print("    weight   portfolio volatility   change vs 60/40")
    for w in W8:
        chg = (port_vol(w) - SB) * 100
        print(f"    {w * 100:5.1f}%   {port_vol(w):.4f}             {chg:+.2f}%p")

    print("\n[2] Minimum-variance weight")
    print(f"    correlation {RHO}: {mv_weight() * 100:+.2f}%")
    print(f"    correlation 0     : {mv_weight(rho=0) * 100:+.2f}%")
    print(f"    a small slice lowers volatility only if corr < sd(60/40)/sd(btc) = {SB / SC:.3f}")

    print("\n[3] Volatility change at a 5% slice as correlation varies")
    for rho in (-0.3, 0.0, 0.1, 0.13, 0.2, 0.3094, 0.5, 1.0):
        print(f"    correlation {rho:+.4f}: {(port_vol(0.05, rho=rho) - SB) * 100:+.2f}pp")

    print("\n[4] Synthetic: 2,000 samples of 142 months with true correlation 0.31")
    rng = random.Random(15)
    sm, sc_m = SB / math.sqrt(12), SC / math.sqrt(12)
    rs = []
    for _ in range(2000):
        x, y = [], []
        for _ in range(142):
            z1, z2 = rng.gauss(0, 1), rng.gauss(0, 1)
            x.append(sm * z1)
            y.append(sc_m * (RHO * z1 + math.sqrt(1 - RHO ** 2) * z2))
        rs.append(corr(x, y))
    rs.sort()
    print(f"    mean {st.mean(rs):.3f}, 2.5%~97.5% [{rs[50]:.3f}, {rs[1949]:.3f}]"
          f" (normal, no fat tails)")


if __name__ == "__main__":
    main()
