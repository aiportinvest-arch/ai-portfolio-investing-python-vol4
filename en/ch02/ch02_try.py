"""Chapter 2, try it: the verdict formula again, and the spread of a Sharpe
difference on made-up data.

Standard library only. No files, no network.
(1) Intervals and labels from the d, s of 18 stored cells and the family value c.
(2) 999 stationary bootstrap draws on 142 synthetic months (not real data) give
    the spread and a max-T value c for a three-cell family. No costs, no
    rebalancing (target weights every month).
"""

import math
import random
import statistics as st

# ---------------------------------------------------------------- (1) verdict formula
C_FAM = 2.50951  # stored family value (S1_BTC)
SESOI = 0.10
# cell: (d, s), copied from results8/main/Q2a/S1_BTC/*.json (5 decimals)
SAVED = {
    "w1_M": (0.04617, 0.02876),
    "w1_Q": (0.06432, 0.03235),
    "w1_A": (0.11621, 0.05060),
    "w2_M": (0.08670, 0.05481),
    "w2_Q": (0.11964, 0.06077),
    "w2_A": (0.19583, 0.08282),
    "w3_M": (0.12161, 0.07807),
    "w3_Q": (0.16614, 0.08526),
    "w3_A": (0.24779, 0.10472),
    "w5_M": (0.17573, 0.11673),
    "w5_Q": (0.23525, 0.12406),
    "w5_A": (0.30131, 0.13439),
    "w7.5_M": (0.21870, 0.15317),
    "w7.5_Q": (0.28637, 0.15870),
    "w7.5_A": (0.32359, 0.16048),
    "w10_M": (0.24179, 0.18035),
    "w10_Q": (0.31142, 0.18384),
    "w10_A": (0.32760, 0.18076),
}


def label(d, s, c=C_FAM, sesoi=SESOI):
    """Last if of core8.judge: a label only when |d| − c·s ≥ yardstick."""
    if abs(d) - c * s >= sesoi:
        return 1 if d > 0 else -1
    return 0


print(
    "(1) Verdicts from stored values (c = %.3f, yardstick ±%.2f)"
    % (C_FAM, SESOI)
)
print(
    f"{'cell':8s}{'d':>8s}{'lo':>9s}{'hi':>8s}{'lab':>5s}{'need|d|':>9s}{'short by':>10s}"
)
zero = 0
for k, (d, s) in SAVED.items():
    lo, hi = d - C_FAM * s, d + C_FAM * s
    need = C_FAM * s + SESOI
    lab = label(d, s)
    zero += lab == 0
    print(
        f"{k:8s}{d:+8.3f}{lo:+9.3f}{hi:+8.3f}{lab:5d}{need:9.3f}{need - abs(d):10.3f}"
    )
print("Cells with label 0:", zero, "/ 18")
print(
    "Range of needed |d|: %.3f ~ %.3f"
    % (
        min(C_FAM * s + SESOI for d, s in SAVED.values()),
        max(C_FAM * s + SESOI for d, s in SAVED.values()),
    )
)

# ---------------------------------------------------------------- (2) synthetic data
rng = random.Random(20261008)
N = 142
eq, bd, tb, bt = [], [], [], []
for _ in range(N):
    z1, z2, z3 = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
    eq.append(0.008 + 0.042 * z1)
    bd.append(0.002 + 0.018 * (0.1 * z1 + math.sqrt(1 - 0.01) * z2))
    # made-up bitcoin: correlation 0.3 with stocks, monthly volatility 20%
    bt.append(0.045 + 0.20 * (0.30 * z1 + math.sqrt(1 - 0.09) * z3))
    tb.append(0.0012)


def sharpe(idx, w):
    ex = [
        (1 - w) * (0.6 * eq[t] + 0.4 * bd[t]) + w * bt[t] - tb[t]
        for t in idx
    ]
    m, s = st.mean(ex), st.stdev(ex)
    return m / s * math.sqrt(12)


def sb_index(n, L, r):
    out = []
    for t in range(n):
        if t == 0 or r.random() < 1.0 / L:
            pos = r.randrange(n)
        else:
            pos = (pos + 1) % n
        out.append(pos)
    return out


W = [0.01, 0.05, 0.10]
base = list(range(N))
d = [sharpe(base, w) - sharpe(base, 0.0) for w in W]
Bn = 999
D = [[] for _ in W]
for b in range(Bn):
    idx = sb_index(N, 6.0, rng)
    s0 = sharpe(idx, 0.0)
    for i, w in enumerate(W):
        D[i].append(sharpe(idx, w) - s0)
s = [st.stdev(x) for x in D]
cen = [st.median(x) for x in D]
Mx = [
    max(abs(D[i][b] - cen[i]) / s[i] for i in range(len(W)))
    for b in range(Bn)
]
Mx.sort()
c = Mx[
    math.ceil(0.95 * Bn) - 1
]  # same spot as numpy quantile "higher"
print()
print(
    "(2) Synthetic data, 142 months, %d stationary draws, mean block 6"
    % Bn
)
print(
    "    60/40 Sharpe in the synthetic data %.3f"
    % sharpe(base, 0.0)
)
for i, w in enumerate(W):
    q = sorted(D[i])
    print(
        f"    weight {w:4.0%}: d {d[i]:+.3f}  std. dev. {s[i]:.3f}"
        f"  2.5~97.5% [{q[24]:+.3f}, {q[974]:+.3f}]"
    )
    print(
        f"               simultaneous [{d[i] - c * s[i]:+.3f}, {d[i] + c * s[i]:+.3f}]"
        f"  label {label(d[i], s[i], c)}"
    )
print(
    "    max-T 95%% value for three cells c = %.3f  (above the one-cell 1.96)"
    % c
)
one = sorted(abs(D[1][b] - cen[1]) / s[1] for b in range(Bn))[
    math.ceil(0.95 * Bn) - 1
]
print("    95%% value for the 5%% cell alone = %.3f" % one)
