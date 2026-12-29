"""Chapter 6, exercise 4: ch06_try.py, but the signal uses px[t + 1] (a deliberate look-ahead leak).

The data are synthetic (independent monthly returns with no trend, fixed seed), not real bitcoin prices.
"""

import math
import random
import sys
from datetime import date

sys.stdout.reconfigure(encoding="utf-8")
random.seed(20261008)
N, WARM, B, COST, SESOI = 142, 12, 999, 0.002, 0.10
r = [
    random.gauss(0.03, 0.20) for _ in range(N)
]  # no trend: last month says nothing about next month
tb = [0.0015] * N


def sharpe(rp, a, b):
    """questions8._sh: annualized Sharpe of the excess over T-bills (sample st. dev.)."""
    ex = [rp[t] - tb[t] for t in range(a, b)]
    mu = sum(ex) / len(ex)
    sd = math.sqrt(sum((e - mu) ** 2 for e in ex) / (len(ex) - 1))
    return mu / sd * math.sqrt(12) if sd > 0 else float("nan")


def rule_pos(kind, L):
    """Wrong version: position t uses the price at the END of month t (its return is inside)."""
    px = [1.0]
    for x in r:
        px.append(px[-1] * (1 + x))
    pos = [0.0] * N
    for t in range(WARM, N):
        if kind == "MA":
            pos[t] = (
                1.0
                if px[t + 1]
                > sum(px[t + 1 - j] for j in range(L)) / L
                else 0.0
            )
        else:
            pos[t] = (
                1.0 if px[t + 1] / px[t + 1 - L] - 1 > 0 else 0.0
            )
    return pos


def timed(pos):
    """questions8._timed: asset if held, else T-bills; a cost at every switch."""
    rp, prev = [0.0] * N, 0.0
    for t in range(WARM, N):
        rp[t] = (
            pos[t] * r[t]
            + (1 - pos[t]) * tb[t]
            - COST * abs(pos[t] - prev)
        )
        prev = pos[t]
    return rp


def controls(pos, U):
    """questions8._controls: share held pi, switch rates p01, p10; Sharpe of random paths."""
    m = N - WARM
    pi = sum(pos[WARM:]) / m
    d0 = sum(1 for t in range(WARM, N - 1) if pos[t] == 0)
    d1 = sum(1 for t in range(WARM, N - 1) if pos[t] == 1)
    n01 = sum(
        1
        for t in range(WARM, N - 1)
        if pos[t] == 0 and pos[t + 1] == 1
    )
    n10 = sum(
        1
        for t in range(WARM, N - 1)
        if pos[t] == 1 and pos[t + 1] == 0
    )
    p01, p10 = (n01 / d0 if d0 else 0.0), (n10 / d1 if d1 else 0.0)
    out = []
    for u in U:
        st, cp = (1.0 if u[WARM] < pi else 0.0), [0.0] * N
        for t in range(WARM, N):
            if t > WARM:
                if st == 1.0 and u[t] < p10:
                    st = 0.0
                elif st == 0.0 and u[t] < p01:
                    st = 1.0
            cp[t] = st
        out.append(sharpe(timed(cp), WARM, N))
    return pi, p01, p10, out


# 1) halving year (questions8.phases with datetime)
HALV = [
    date(2012, 11, 1),
    date(2016, 7, 1),
    date(2020, 5, 1),
    date(2024, 4, 1),
]


def phase(y, m):
    last = max(h for h in HALV if (h.year, h.month) <= (y, m))
    months = (y - last.year) * 12 + (m - last.month)
    return min(months // 12 + 1, 4)


print(
    "Phase examples:",
    "  ".join(
        f"{y}-{m:02d} {phase(y, m)}"
        for y, m in (
            (2014, 9),
            (2016, 6),
            (2016, 7),
            (2017, 12),
            (2021, 11),
            (2026, 6),
        )
    ),
)

# 2) 8 rules and their controls (one shared stream of uniforms)
rng = random.Random(8)
U = [[rng.random() for _ in range(N)] for _ in range(B)]
bh = sharpe(timed([1.0] * N), WARM, N)
print(f"Buy-and-hold Sharpe {bh:.3f}")
print(
    "rule     share     p01   p10   rule SR    ctl median  d     ctl 2.5-97.5%"
)
d, D, names = [], [], []
for kind in ("MA", "TSMOM"):
    for L in (3, 6, 9, 12):
        pos = rule_pos(kind, L)
        s_rule = sharpe(timed(pos), WARM, N)
        pi, p01, p10, ctl = controls(pos, U)
        cs = sorted(ctl)
        med = cs[B // 2]
        d.append(s_rule - med)
        D.append([x - med for x in ctl])
        names.append(f"{kind}{L}")
        print(
            f"{kind + str(L):8s}  {pi:.2f}   {p01:.2f}  {p10:.2f}   {s_rule:+.3f}    "
            f"{med:+.3f}   {s_rule - med:+.3f}  [{cs[int(0.025 * B)]:+.2f}, "
            f"{cs[int(0.975 * B)]:+.2f}]"
        )

# 3) verdict: st. dev. s by rule; c = 95th pct. of the largest |D|/s over 8 rules
s = [
    math.sqrt(sum(x * x for x in col) / (B - 1)) for col in D
]  # D is already centred
mx = sorted(
    max(abs(D[k][b]) / s[k] for k in range(8)) for b in range(B)
)
c = mx[math.ceil(0.95 * (B - 1))]
lab = [
    0 if abs(d[k]) - c * s[k] < SESOI else (1 if d[k] > 0 else -1)
    for k in range(8)
]
print(f"Simultaneous multiplier c = {c:.2f}, labels {lab}")
print(
    "Book: BTC_MA6 d +0.325 [-0.38, +1.03], c 3.36, all 16 labels 0 / halving year 1 +0.0795 "
    "[-0.029, +0.188]"
)
