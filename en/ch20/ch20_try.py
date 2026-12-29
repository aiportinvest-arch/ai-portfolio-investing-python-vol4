"""Chapter 20 hands-on: the share of 60/40 variance carried by a 5%
slice (Euler split) by hand; why it grows with volatility even at low
correlation; what an equal-weight basket removes; volatility drag.

Standard library only. The 9.34% 60/40 volatility of (1)(2) is typed
in from the stored results of the main book; the monthly returns of
(3)(4)(5) are synthetic normal draws, not market data.
"""
import math
import random
import statistics as st

W = 0.05
SP = 0.0934          # 60/40 yearly volatility (stored V9, rounded)


def share(sc, rho, w=W, sp=SP):
    """Variance share of a slice w, coin volatility sc, corr. rho."""
    cov = rho * sc * sp
    var_mix = (1 - w) ** 2 * sp * sp + w * w * sc * sc + 2 * w * (1 - w) * cov
    return (w * w * sc * sc + w * (1 - w) * cov) / var_mix


print("(1) share = [w²sc² + w(1-w)cov] / mix variance, 60/40 vol 9.34%")
print("   coin vol.     corr 0.0  corr 0.1  corr 0.2  corr 0.3")
for sc in (0.70, 1.00, 1.50, 2.90, 3.60):
    cells = "  ".join(f"{share(sc, r) * 100:7.1f}" for r in (0.0, 0.1, 0.2, 0.3))
    print(f"   {sc * 100:8.0f}%   {cells}")
print(f"   bitcoin-like (72%, 0.31) {share(0.72, 0.31) * 100:.1f}%"
      f"  XRP-like (288%, 0.10) {share(2.88, 0.10) * 100:.1f}%")

print("(2) Correlation needed for the same share (20.5%) by volatility")
target = share(0.72, 0.31)
for sc in (0.72, 0.85, 1.00, 1.20):
    lo, hi = -0.6, 1.0
    if share(sc, lo) > target:
        print(f"   vol. {sc * 100:4.0f}%: even at corr. -0.6 share {share(sc, lo) * 100:.1f}%")
        continue
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if share(sc, mid) < target else (lo, mid)
    print(f"   vol. {sc * 100:4.0f}%: needs corr. {lo:+.3f} for that share")

rng = random.Random(20)
N = 120
print("(3) Synthetic 120 months: do the two Euler shares add to 1?")
p = [rng.gauss(0.006, SP / math.sqrt(12)) for _ in range(N)]
c = [0.03 + 1.5 / math.sqrt(12) * (0.2 * (x - 0.006) / (SP / math.sqrt(12))
     + math.sqrt(1 - 0.04) * rng.gauss(0, 1)) for x in p]
mix = [(1 - W) * a + W * b for a, b in zip(p, c)]
vm = st.variance(mix)
cv = st.covariance(p, c)
s_c = (W * W * st.variance(c) + W * (1 - W) * cv) / vm
s_p = ((1 - W) ** 2 * st.variance(p) + W * (1 - W) * cv) / vm
print(f"   coin {s_c:.4f} + 60/40 {s_p:.4f} = {s_c + s_p:.12f}")
print(f"   sample corr. {st.correlation(p, c):.3f},"
      f" coin volatility {st.stdev(c) * math.sqrt(12) * 100:.0f}%")
dv = (st.stdev(mix) - st.stdev(p)) * math.sqrt(12) * 100
print(f"   added volatility {dv:.2f} pts, risk multiple {s_c / W:.2f}")

print("(4) Synthetic: basket of seven coins, each 150% volatility")
for rho in (0.3, 0.5, 0.7):
    f = math.sqrt((1 + 6 * rho) / 7)
    print(f"   corr. {rho}: theory {f:.3f} -> basket {150 * f:.0f}%,"
          f" share {share(1.5 * f, 0.25) * 100:.1f}%")
sims = []
for _ in range(400):
    z0 = [rng.gauss(0, 1) for _ in range(N)]
    coins = [[1.5 / math.sqrt(12) * (math.sqrt(0.5) * z0[t]
              + math.sqrt(0.5) * rng.gauss(0, 1)) for t in range(N)] for _ in range(7)]
    bsk = [sum(col) / 7 for col in zip(*coins)]
    sims.append(st.stdev(bsk) * math.sqrt(12) / 1.5)
print(f"   400 draws at corr. 0.5: mean ratio {st.mean(sims):.3f},"
      f" 5~95% {sorted(sims)[20]:.3f}~{sorted(sims)[379]:.3f}")

print("(5) Synthetic: same 4% monthly mean, median compound growth")
for sig in (0.70, 1.50, 3.00):
    g = []
    for _ in range(300):
        r = [max(-0.95, rng.gauss(0.04, sig / math.sqrt(12))) for _ in range(N)]
        g.append(math.exp(sum(math.log1p(x) for x in r) * 12 / N) - 1)
    g.sort()
    print(f"   volatility {sig * 100:4.0f}%: median growth {g[150] * 100:7.1f}%,"
          f" 5~95% {g[15] * 100:6.1f}~{g[284] * 100:7.1f}%")
