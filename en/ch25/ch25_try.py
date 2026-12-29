"""Chapter 25, try it yourself: the weight-path functions and vh8.port in
the standard library. A constant weight and an age-falling path are
compared on synthetic data (142 made-up months). This is not real
data, and the numbers are not real performance.
"""

import math
import random
import statistics as st

SEED = 2025
N_LIFE, MONTHS, SAVE = 500, 720, 360
CO, CC = 0.0002, 0.002  # stocks, bonds 0.02%; bitcoin 0.2%


def fake_history(n=142, seed=SEED):
    """Synthetic real monthly returns (stocks, bonds, bitcoin)."""
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        z1, z2, z3 = (
            rnd.gauss(0, 1),
            rnd.gauss(0, 1),
            rnd.gauss(0, 1),
        )
        e = 0.0110 + 0.040 * z1
        b = 0.0010 + 0.015 * (0.2 * z1 + 0.98 * z2)
        c = 0.0400 + 0.200 * (0.35 * z1 + 0.94 * z3)
        out.append([e, b, max(c, -0.75)])
    return out


def equal_mean(hist):
    """Move bitcoin's mean to the stock mean; keep its swings."""
    me = st.mean(h[0] for h in hist)
    mc = st.mean(h[2] for h in hist)
    return [[h[0], h[1], h[2] - mc + me] for h in hist]


def sb_index(n, L, total, rnd):
    """One life: stationary block bootstrap, mean block L months."""
    idx, cur = [], 0
    for t in range(n):
        if t == 0 or rnd.random() < 1.0 / L:
            cur = rnd.randrange(total)
        else:
            cur = (cur + 1) % total
        idx.append(cur)
    return idx


def path_w(name, t):
    """Three of the five paths in vh8.py:25-31."""
    if name == "fixed0":
        return 0.0
    if name == "fixed10":
        return 0.10
    if t < 240:  # glide10
        return 0.10
    return 0.10 * (360 - t) / 120.0 if t < 360 else 0.0


def port(life, wpath):
    """One-life vh8.port: cost on target minus drifted weight."""
    r, pe, pb, pc = [], 0.0, 0.0, 0.0
    for t, (e, b, c) in enumerate(life):
        w = wpath[t]
        te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
        gross = te * e + tb * b + tc * c
        cost = CO * (abs(te - pe) + abs(tb - pb)) + CC * abs(
            tc - pc
        )
        r.append(gross - cost)
        g1 = 1 + gross
        pe, pb, pc = (
            te * (1 + e) / g1,
            tb * (1 + b) / g1,
            tc * (1 + c) / g1,
        )
    return r


def one_life(r, tau):
    W = 0.0
    for k in range(SAVE):
        W = (W + 1.0 / 12.0) * (1 + r[k])
    idx, peak, dd = 1.0, 1.0, 0.0  # worst fall, months 300-359
    for k in range(300, 360):
        idx *= 1 + r[k]
        peak = max(peak, idx)
        dd = min(dd, idx / peak - 1)
    wd = 0.04 / 12.0 * W / (1.0 - tau)  # 4% of wealth, after tax
    Wf, ruin = W, False
    for k in range(SAVE, MONTHS):
        Wf = (Wf - wd) * (1 + r[k])
        if Wf <= 0:
            ruin = True
            break
    return W, dd, ruin


def q(xs, p):
    s = sorted(xs)
    i = p * (len(s) - 1)
    lo = math.floor(i)
    return s[lo] + (s[min(lo + 1, len(s) - 1)] - s[lo]) * (i - lo)


def main():
    hist = fake_history()
    scen = {"history": hist, "equal_mean": equal_mean(hist)}
    print(
        "synthetic 142 months (monthly mean): stocks %.2f%%,"
        " bitcoin %.2f%% (history), %.2f%% (equal_mean)"
        % (
            100 * st.mean(h[0] for h in hist),
            100 * st.mean(h[2] for h in hist),
            100 * st.mean(h[2] for h in scen["equal_mean"]),
        )
    )
    paths = ("fixed0", "fixed10", "glide10")
    wp = {p: [path_w(p, t) for t in range(MONTHS)] for p in paths}
    g = wp["glide10"]
    print(
        "glide10 weight: m0 %.3f | m239 %.3f | m300 %.3f"
        " | m359 %.4f | m360 %.3f"
        % (g[0], g[239], g[300], g[359], g[360])
    )
    rnd = random.Random(SEED + 1)
    lives = [sb_index(MONTHS, 6.0, 142, rnd) for _ in range(N_LIFE)]
    print(f"{N_LIFE} lives, mean block 6 months")
    print(
        "scenario    path      wealth med    p10 avg fall fall>30%"
        " out t0 out t22"
    )
    ruin_sets = {}
    for sn, H in scen.items():
        for p in paths:
            Ws, dds, r0, r22 = [], [], [], []
            for li in lives:
                r = port([H[i] for i in li], wp[p])
                W, dd, ru0 = one_life(r, 0.0)
                _, _, ru22 = one_life(r, 0.22)
                Ws.append(W)
                dds.append(dd)
                r0.append(ru0)
                r22.append(ru22)
            ruin_sets[(sn, p)] = r0
            d30 = sum(d < -0.3 for d in dds) / N_LIFE
            print(
                f"{sn:<11} {p:<8} {st.median(Ws):>10.1f} {q(Ws, 0.1):>8.1f}"
                f" {st.mean(dds):>8.1%} {d30:>7.1%}"
                f" {sum(r0) / N_LIFE:>9.1%} {sum(r22) / N_LIFE:>6.1%}"
            )
    a, b = (
        ruin_sets[("history", "glide10")],
        ruin_sets[("history", "fixed0")],
    )
    same = sum(x == y for x, y in zip(a, b))
    print(
        f"glide10 and fixed0 run out identically: {same}/{N_LIFE}"
    )
    print("main book (20,000 lives):")
    for line in (
        "history    fixed0  med  80.1 p10  52.5 out 1.74% f30  3.1%",
        "history    fixed10 med 233.7 p10 108.9 out 0.24% f30  8.7%",
        "history    glide10 med 182.3 p10  92.8 out 1.74% f30  3.7%",
        "equal_mean fixed10 med  82.8 p10  42.2 out 8.77% f30 20.1%",
        "equal_mean glide10 med  82.5 p10  45.9 out 1.74% f30  5.2%",
    ):
        print("  " + line)


if __name__ == "__main__":
    main()
