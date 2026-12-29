"""Chapter 5, try it: stress flags, episodes, correlation gap with intervals, drawdowns (standard library).

The data are synthetic (fixed seed), not real stock or bitcoin prices. In them the correlation is made
the same in stress and other months (true gap 0). The last lines print the book's stored values as constants.
"""

import math
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
random.seed(20261008)
N_PRE, N = (
    240,
    142,
)  # 20 years before the sample (peak only) + 142 sample months
B, L, SESOI = (
    999,
    6.0,
    0.15,
)  # resamples (book: 1999), mean block, yardstick


# ---- synthetic monthly returns: stocks, bonds, bitcoin (corr. with stocks about 0.3)
eq, bd, btc = [], [], []
for t in range(N_PRE + N):
    z1, z2, z3 = (
        random.gauss(0, 1),
        random.gauss(0, 1),
        random.gauss(0, 1),
    )
    e = 0.008 + 0.040 * z1
    eq.append(e)
    bd.append(0.003 + 0.020 * (0.1 * z1 + math.sqrt(1 - 0.01) * z2))
    btc.append(
        0.030 + 0.200 * (0.3 * z1 + math.sqrt(1 - 0.09) * z3)
    )


def stress_flags(r, thr=-0.10):
    """Same rule as run8.py:54-58: 1 if the cumulated index is thr or more below its peak so far."""
    v, pk, out = 1.0, 1.0, []
    for x in r:
        v *= 1 + x
        pk = max(pk, v)
        out.append(1 if v / pk - 1 <= thr else 0)
    return out


def episodes(st):
    """questions8.py:110-112: switches from calm to stress (plus 1 if month one is stress)."""
    return sum(
        1 for a, b in zip(st[:-1], st[1:]) if b and not a
    ) + (1 if st[0] else 0)


def corr(x, y):
    n = len(x)
    if n < 3:
        return float("nan")
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return (
        sxy / math.sqrt(sxx * syy)
        if sxx > 0 and syy > 0
        else float("nan")
    )


def corr_diff(rows):
    """rows: (stock, bond, btc, stress) -> stress corr. minus other corr. for BTC-stock, BTC-bond."""
    out = []
    for col in (0, 1):
        g1 = [(r[2], r[col]) for r in rows if r[3]]
        g0 = [(r[2], r[col]) for r in rows if not r[3]]
        out.append(
            corr([a for a, _ in g1], [b for _, b in g1])
            - corr([a for a, _ in g0], [b for _, b in g0])
        )
    return out


def sb_index(n, L, rng):
    """core8.sb_index in one line: new block with probability 1/L, else the next month (circular)."""
    out = []
    for t in range(n):
        if t == 0 or rng.random() < 1 / L:
            cur = rng.randrange(n)
        else:
            cur = (cur + 1) % n
        out.append(cur)
    return out


def dd_stats(r):
    """Same rule as desc8.py:19-30: max drawdown, longest time under water, 'unrecovered' flag."""
    v, pk, dd = 1.0, 1.0, []
    for x in r:
        v *= 1 + x
        pk = max(pk, v)
        dd.append(v / pk - 1)
    longest = cur = 0
    for x in dd:
        cur = cur + 1 if x < 0 else 0
        longest = max(longest, cur)
    return min(dd), longest, (dd[-1] < 0 and cur == longest)


# ---- 1) stress flags: peak from the long history vs. from the sample only
st_long = stress_flags(eq)[N_PRE:]
st_in = stress_flags(eq[N_PRE:])
rows = [
    (eq[N_PRE + t], bd[N_PRE + t], btc[N_PRE + t], st_long[t])
    for t in range(N)
]
print(
    f"Synthetic data, {N} months: stress months {sum(st_long)}, episodes {episodes(st_long)} "
    f"(in-sample peak only: {sum(st_in)}, {episodes(st_in)})"
)

# ---- 2) correlation gap and verdict (median-centred max-T, a short core8.judge)
d = corr_diff(rows)
rng = random.Random(5)
D = []
for b in range(B):
    ix = sb_index(N, L, rng)
    D.append(corr_diff([rows[i] for i in ix]))
names = ["BTC-stock", "BTC-bond"]
ok = [row for row in D if not any(math.isnan(x) for x in row)]
nanfrac = 1 - len(ok) / B
s = [
    math.sqrt(
        sum(
            (row[k] - sum(r[k] for r in ok) / len(ok)) ** 2
            for row in ok
        )
        / (len(ok) - 1)
    )
    for k in (0, 1)
]
cen = [sorted(r[k] for r in ok)[len(ok) // 2] for k in (0, 1)]
mx = sorted(
    max(abs(row[k] - cen[k]) / s[k] for k in (0, 1)) for row in ok
)
c = mx[
    math.ceil(0.95 * (len(mx) - 1))
]  # 95th percentile (upper value)
print(
    f"{B} resamples, NaN {nanfrac:.1%}, simultaneous multiplier c = {c:.2f}"
)
for k in (0, 1):
    g1 = [(r[2], r[k]) for r in rows if r[3]]
    g0 = [(r[2], r[k]) for r in rows if not r[3]]
    r1 = corr([a for a, _ in g1], [b for _, b in g1])
    r0 = corr([a for a, _ in g0], [b for _, b in g0])
    lo, hi = d[k] - c * s[k], d[k] + c * s[k]
    lab = (
        0
        if abs(d[k]) - c * s[k] < SESOI
        else (1 if d[k] > 0 else -1)
    )
    print(
        f"  {names[k]}: stress {r1:+.2f}, other {r0:+.2f}, gap {d[k]:+.2f} [{lo:+.2f}, {hi:+.2f}]  "
        f"label {lab:+d}"
    )

# ---- 3) drawdowns: stocks, bitcoin, 95% stocks + 5% bitcoin (reset monthly)
mix = [0.95 * r[0] + 0.05 * r[2] for r in rows]
for nm, ser in (
    ("stocks", [r[0] for r in rows]),
    ("bitcoin", [r[2] for r in rows]),
    ("95% stk + 5% BTC", mix),
):
    dep, ln, un = dd_stats(ser)
    print(
        f"  {nm:16s} max draw. {dep:+6.1%}  longest UW {ln:3d} mo.  unrecovered {un}"
    )

# ---- 4) flag pitfall: under water at the end but not the longest spell gives False
toy = [-0.3, 0.1, 0.1, 0.1, 0.2] + [0.01] * 3 + [-0.05, 0.01]
print(
    "  toy series:", [round(x, 2) for x in toy], "->", dd_stats(toy)
)

# ---- 5) the book's stored values (results8/main), as constants
print("Book: stress months 16, episodes 3, c = 2.92")
for nm, dd_, s_ in (
    ("BTC-US_EQ", 0.3977, 0.1857),
    ("BTC-US_BOND", 0.2118, 0.3594),
    ("ETH-US_EQ", 0.5532, 0.2554),
    ("ETH-US_BOND", 0.0487, 0.3943),
):
    print(
        f"  {nm:12s} gap {dd_:+.2f} [{dd_ - 2.9219 * s_:+.2f}, {dd_ + 2.9219 * s_:+.2f}]"
    )
for nm, dep, ln, u in (
    ("BTC_daily", -0.834, 1079, " days"),
    ("60_40", -0.204, 26, " months"),
    ("60_40+BTC5%", -0.222, 25, " months"),
):
    print(f"  {nm:12s} max draw. {dep:+.1%}  longest UW {ln}{u}")
