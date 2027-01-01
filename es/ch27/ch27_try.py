"""Capítulo 27, pruébelo usted mismo: desde los mismos 80 al jubilarse,
corre cinco reglas de retiro (fija, a tasa, años restantes, límites
simples, variante G-K) una vida a la vez y mide el faltante acumulado
y la proporción de vidas con faltante.
La lógica de vi8.withdraw, vj8.withdraw_gr y vk8.withdraw_gk en la
biblioteca estándar. Datos sintéticos (142 meses inventados, 400
vidas), no son datos reales. Sin impuesto ni ingreso estable.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")
import random
import statistics as st

SEED = 2033
N_LIFE = 400
S, W0, T = 3.2033, 80.0, 360
CO, CC = 0.0002, 0.002
BAND, STEP, NO_CUT, CAP = 0.20, 0.10, 15, 0.06
RULES = ("fixed", "rate", "finite", "gr", "gk")


def fake_history(n=142, seed=SEED):
    """Rendimientos reales e inflación mensual sintéticos."""
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        z1, z2, z3, z4 = (rnd.gauss(0, 1) for _ in range(4))
        e = 0.0070 + 0.040 * z1
        b = 0.0010 + 0.015 * (0.2 * z1 + 0.98 * z2)
        c = max(0.030 + 0.200 * (0.35 * z1 + 0.94 * z3), -0.70)
        cpi = 0.0025 + 0.0030 * z4
        out.append([e, b, c, cpi])
    return out


def levels(hist):
    me = st.mean(h[0] for h in hist)
    mc = st.mean(h[2] for h in hist)
    return {
        "equal": [[h[0], h[1], h[2] - mc + me, h[3]] for h in hist],
        "history": hist,
    }


def sb_index(n, L, total, rnd):
    idx, cur = [], 0
    for t in range(n):
        cur = (
            rnd.randrange(total)
            if t == 0 or rnd.random() < 1.0 / L
            else (cur + 1) % total
        )
        idx.append(cur)
    return idx


def port(life, w):
    r, pe, pb, pc = [], 0.0, 0.0, 0.0
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    for e, b, c, _ in life:
        gross = te * e + tb * b + tc * c
        r.append(
            gross
            - (
                CO * (abs(te - pe) + abs(tb - pb))
                + CC * abs(tc - pc)
            )
        )
        g1 = 1 + gross
        pe, pb, pc = (
            te * (1 + e) / g1,
            tb * (1 + b) / g1,
            tc * (1 + c) / g1,
        )
    return r


def withdraw(rule, r, cpi):
    """Una vida: faltante total, meses con faltante, saldo final."""
    W, need, s, rate0 = W0, S / 12.0, S, S / W0
    Wstart, ret_y, inf_y = W, 1.0, 1.0
    cum, months = 0.0, 0
    for t in range(T):
        k = t // 12
        if t % 12 == 0:
            Wstart = W
            if (
                rule == "gr" and 0 < k < T // 12 - NO_CUT
            ):  # vj8.py:51-53
                rate = s / max(W, 1e-12)
                if rate > (1 + BAND) * rate0:
                    s *= 1 - STEP
                elif rate < (1 - BAND) * rate0:
                    s *= 1 + STEP
            if rule == "gk" and k > 0:  # vk8.py:73-83
                pi = inf_y - 1.0
                s *= (
                    1 / (1 + pi)
                    if ret_y < 1.0
                    else min(1 + pi, 1 + CAP) / (1 + pi)
                )
                rate = s / max(W, 1e-12)
                if (
                    k < T // 12 - NO_CUT
                    and rate > (1 + BAND) * rate0
                ):
                    s *= 1 - STEP
                if rate < (1 - BAND) * rate0:
                    s *= 1 + STEP
            ret_y, inf_y = 1.0, 1.0
        if rule == "fixed":
            net = need
        elif rule == "rate":
            net = 0.04 * Wstart / 12.0
        elif rule == "finite":
            net = Wstart / (T // 12 - k) / 12.0
        else:
            net = s / 12.0
        pay = min(net, W)
        short = max(need - pay, 0.0)
        if short > 1e-12:
            cum += short
            months += 1
        W = (W - pay) * (1 + r[t])
        ret_y *= (1 + r[t]) * (1 + cpi[t])
        inf_y *= 1 + cpi[t]
    return cum, months, W


def main():
    hist = fake_history()
    LV = levels(hist)
    rnd = random.Random(SEED + 1)
    lives = [
        sb_index(T, 6.0, len(hist), rnd) for _ in range(N_LIFE)
    ]
    print(
        f"S = {S}, 4% × W0 = {0.04 * W0:.4f}: la regla de tasa queda"
        f" corta {S - 0.04 * W0:.4f} desde el año uno"
    )
    print(
        f"años restantes, pago del año uno = 80/30 = {W0 / 30:.3f} < S"
    )
    print(
        "sintético, 400 vidas. falt. acum.: promedio por vida,"
        " años de aportes"
    )
    print("nivel    peso  regla   falt. acum  vidas falt.  sin din.")
    for lv in ("equal", "history"):
        for w in (0.0, 0.05):
            rets = [
                port([LV[lv][i] for i in li], w) for li in lives
            ]
            cpis = [[LV[lv][i][3] for i in li] for li in lives]
            for rule in RULES:
                res = [
                    withdraw(rule, r, c) for r, c in zip(rets, cpis)
                ]
                cum = st.mean(x[0] for x in res)
                p = sum(x[1] > 0 for x in res) / N_LIFE
                ruin = sum(x[2] <= 1e-12 for x in res) / N_LIFE
                print(
                    f"{lv:<8} {w:>4.0%}  {rule:<7} {cum:>9.2f} {p:>12.1%} {ruin:>10.1%}"
                )
    print(
        "libro (20,000 vidas, sin impuesto ni ingreso):"
        "\nfaltante acumulado / vidas con faltante"
    )
    for line in (
        "equal w0:   fixed 0.24/1.8%  rate 3.67/100%\n"
        "    finite 2.09/100%  gr 3.33/29.5%  gk 3.59/62.5%",
        "equal w5:   fixed 0.72/4.1%  rate 5.18/100%\n"
        "    finite 2.69/100%  gr 4.73/38.1%  gk 4.76/65.2%",
        "history w5: fixed 0.07/0.4%  rate 1.36/100%\n"
        "    finite 1.59/100%  gr 1.50/20.3%  gk 1.39/45.3%",
    ):
        print("  " + line)


if __name__ == "__main__":
    main()
