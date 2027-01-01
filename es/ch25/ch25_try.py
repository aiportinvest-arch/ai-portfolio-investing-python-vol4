"""Capítulo 25, pruébelo usted mismo: las funciones de trayectoria de
pesos y vh8.port con la biblioteca estándar. Se comparan un peso
constante y uno que baja con la edad en datos sintéticos (142 meses
inventados). No son datos reales y las cifras no son desempeño real.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")
import math
import random
import statistics as st

SEED = 2025
N_LIFE, MONTHS, SAVE = 500, 720, 360
CO, CC = 0.0002, 0.002  # acciones y bonos 0.02%; bitcoin 0.2%


def fake_history(n=142, seed=SEED):
    """Rendimientos reales mensuales sintéticos."""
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
    """Mueve la media de bitcoin a la de las acciones."""
    me = st.mean(h[0] for h in hist)
    mc = st.mean(h[2] for h in hist)
    return [[h[0], h[1], h[2] - mc + me] for h in hist]


def sb_index(n, L, total, rnd):
    """Una vida: bootstrap estacionario, bloque medio de L meses."""
    idx, cur = [], 0
    for t in range(n):
        if t == 0 or rnd.random() < 1.0 / L:
            cur = rnd.randrange(total)
        else:
            cur = (cur + 1) % total
        idx.append(cur)
    return idx


def path_w(name, t):
    """Tres de las cinco trayectorias de vh8.py:25-31."""
    if name == "fixed0":
        return 0.0
    if name == "fixed10":
        return 0.10
    if t < 240:  # glide10
        return 0.10
    return 0.10 * (360 - t) / 120.0 if t < 360 else 0.0


def port(life, wpath):
    """vh8.port de una vida: costo sobre meta menos peso desviado."""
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
    idx, peak, dd = 1.0, 1.0, 0.0  # peor caída, meses 300-359
    for k in range(300, 360):
        idx *= 1 + r[k]
        peak = max(peak, idx)
        dd = min(dd, idx / peak - 1)
    wd = 0.04 / 12.0 * W / (1.0 - tau)  # 4% de la riqueza, neto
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
        "142 meses sintéticos (media mensual): acciones %.2f%%,"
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
        "peso glide10: m0 %.3f | m239 %.3f | m300 %.3f"
        " | m359 %.4f | m360 %.3f"
        % (g[0], g[239], g[300], g[359], g[360])
    )
    rnd = random.Random(SEED + 1)
    lives = [sb_index(MONTHS, 6.0, 142, rnd) for _ in range(N_LIFE)]
    print(f"{N_LIFE} vidas, bloque medio de 6 meses")
    print(
        "escenario   tray.     riqueza med    p10 caída m. c.>30%"
        " sin t0 sin t22"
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
                f"{sn:<11} {p:<8} {st.median(Ws):>11.1f} {q(Ws, 0.1):>8.1f}"
                f" {st.mean(dds):>8.1%} {d30:>7.1%}"
                f" {sum(r0) / N_LIFE:>9.1%} {sum(r22) / N_LIFE:>6.1%}"
            )
    a, b = (
        ruin_sets[("history", "glide10")],
        ruin_sets[("history", "fixed0")],
    )
    same = sum(x == y for x, y in zip(a, b))
    print(
        f"glide10 y fixed0 se quedan sin dinero igual: {same}/{N_LIFE}"
    )
    print("libro original (20,000 vidas):")
    for line in (
        "history    fixed0  med  80.1 p10  52.5 sin 1.74% c30  3.1%",
        "history    fixed10 med 233.7 p10 108.9 sin 0.24% c30  8.7%",
        "history    glide10 med 182.3 p10  92.8 sin 1.74% c30  3.7%",
        "equal_mean fixed10 med  82.8 p10  42.2 sin 8.77% c30 20.1%",
        "equal_mean glide10 med  82.5 p10  45.9 sin 1.74% c30  5.2%",
    ):
        print("  " + line)


if __name__ == "__main__":
    main()
