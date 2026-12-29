"""Chapter 3, try it: the risk multiple from a two-asset formula, and the
verdicts again from stored values.

Standard library only. No files, no network.
(1) Volatility and correlation of bitcoin and 60/40 (measured by ch03_real.py)
    give m(w) = cov(c, P) / var(P) at eight weights.
(2) Intervals and labels from stored d (= m - 2), s and the family value c.
(3) 120 synthetic months: do the Euler shares add to 1, and how do the multiple
    and the volatility ratio differ?
"""

import math
import random
import statistics as st

# ---------------------------------------------------------------- (1) two-asset formula
SC, S0, RHO = (
    0.7191,
    0.0934,
    0.3094,
)  # bitcoin and 60/40 vol, corr (142 months)
W8 = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]


def multiple(w, sc=SC, s0=S0, rho=RHO):
    """cov(c, P) / var(P) for P = (1-w)·60/40 + w·BTC."""
    cov_cp = (1 - w) * rho * sc * s0 + w * sc * sc
    var_p = (
        (1 - w) ** 2 * s0 * s0
        + 2 * w * (1 - w) * rho * sc * s0
        + (w * sc) ** 2
    )
    return cov_cp / var_p


print(
    "(1) Formula: bitcoin vol %.3f, 60/40 vol %.3f, correlation %.3f"
    % (SC, S0, RHO)
)
print("  weight  multiple  risk share (= weight x multiple)")
for w in W8:
    m = multiple(w)
    print(f"    {w:5.1%}  {m:5.2f}   {w * m:6.1%}")
peak = max((multiple(k / 1000), k / 1000) for k in range(1, 400))
print(
    "    largest multiple at weight %.1f%% (multiple %.2f)"
    % (peak[1] * 100, peak[0])
)

# ---------------------------------------------------------------- (2) stored verdicts
C_FAM, SESOI = (
    2.44107,
    0.5,
)  # stored family value (S1_BTC), yardstick
SAVED = {  # cell: (d, s), from results8/main/Q3/S1_BTC/*.json
    "w0.5": (0.62713, 0.43054),
    "w1": (0.85677, 0.42271),
    "w2": (1.26740, 0.44464),
    "w3": (1.60987, 0.48951),
    "w5": (2.09360, 0.56159),
    "w7.5": (2.37613, 0.56941),
    "w10": (2.40730, 0.51601),
    "w15": (2.09841, 0.36708),
}
print()
print(
    "(2) Verdicts from stored values (d = multiple - 2, c = %.3f, ±%.1f)"
    % (C_FAM, SESOI)
)
print(
    "    cell  multiple lo(d)   hi(d)  lab  lower end - yardstick"
)
for k, (d, s) in SAVED.items():
    lo, hi = d - C_FAM * s, d + C_FAM * s
    lab = (1 if d > 0 else -1) if abs(d) - C_FAM * s >= SESOI else 0
    print(
        f"    {k:6s}{d + 2:6.2f}  {lo:+6.2f}  {hi:+6.2f}  {lab:3d}   {lo - SESOI:+6.3f}"
    )

# ---------------------------------------------------------------- (3) synthetic data
rng = random.Random(3)
N = 120
eq, bd, bt = [], [], []
for _ in range(N):
    z1, z2, z3 = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
    eq.append(0.007 + 0.042 * z1)
    bd.append(0.002 + 0.018 * z2)
    bt.append(0.03 + 0.20 * (0.3 * z1 + math.sqrt(0.91) * z3))


def cov(a, b):
    ma, mb = st.mean(a), st.mean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (
        len(a) - 1
    )


w = 0.05
P = [
    (1 - w) * (0.6 * e + 0.4 * b) + w * c
    for e, b, c in zip(eq, bd, bt)
]
vp = cov(P, P)
share_e = (1 - w) * 0.6 * cov(eq, P) / vp
share_b = (1 - w) * 0.4 * cov(bd, P) / vp
share_c = w * cov(bt, P) / vp
P0 = [0.6 * e + 0.4 * b for e, b in zip(eq, bd)]
print()
print("(3) Synthetic data, 120 months, 5% bitcoin")
print(
    f"    variance shares: stocks {share_e:.3f}  bonds {share_b:.3f}"
    f"  bitcoin {share_c:.3f}"
    f"  sum {share_e + share_b + share_c:.3f}"
)
print(
    f"    bitcoin multiple {share_c / w:.2f}  /  volatility ratio to 60/40"
    f" {math.sqrt(vp / cov(P0, P0)):.3f}"
)
