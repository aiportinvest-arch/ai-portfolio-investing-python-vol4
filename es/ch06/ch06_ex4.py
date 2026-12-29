"""Capítulo 6, ejercicio 4: ch06_try.py, pero la señal usa px[t + 1]
(una fuga de futuro a propósito).

Los datos son sintéticos (rendimientos mensuales independientes, sin
tendencia, semilla fija), no precios reales de bitcoin.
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
]  # sin tendencia: un mes no dice nada del siguiente
tb = [0.0015] * N


def sharpe(rp, a, b):
    """questions8._sh: razón de Sharpe anualizada del exceso sobre
    letras del Tesoro (desv. est. muestral)."""
    ex = [rp[t] - tb[t] for t in range(a, b)]
    mu = sum(ex) / len(ex)
    sd = math.sqrt(sum((e - mu) ** 2 for e in ex) / (len(ex) - 1))
    return mu / sd * math.sqrt(12) if sd > 0 else float("nan")


def rule_pos(kind, L):
    """Versión errónea: la posición t usa el precio del FINAL del mes t
    (su rendimiento está dentro)."""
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
    """questions8._timed: el activo si se mantiene; si no, letras;
    un costo en cada cambio."""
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
    """questions8._controls: parte mantenida pi, tasas de cambio p01 y
    p10; razón de Sharpe de trayectorias al azar."""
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


# 1) año del halving (questions8.phases con datetime)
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
    "Ejemplos de año:",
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

# 2) 8 reglas y sus controles (una sola serie de uniformes)
rng = random.Random(8)
U = [[rng.random() for _ in range(N)] for _ in range(B)]
bh = sharpe(timed([1.0] * N), WARM, N)
print(f"Razón de Sharpe de mantener siempre {bh:.3f}")
print(
    "regla    parte     p01   p10   regla RS   mediana ctl  d     ctl 2.5-97.5%"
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

# 3) veredicto: s por regla; c = perc. 95 del mayor |D|/s de 8 reglas
s = [
    math.sqrt(sum(x * x for x in col) / (B - 1)) for col in D
]  # D ya está centrada
mx = sorted(
    max(abs(D[k][b]) / s[k] for k in range(8)) for b in range(B)
)
c = mx[math.ceil(0.95 * (B - 1))]
lab = [
    0 if abs(d[k]) - c * s[k] < SESOI else (1 if d[k] > 0 else -1)
    for k in range(8)
]
print(f"Multiplicador simultáneo c = {c:.2f}, etiquetas {lab}")
print(
    "Libro: BTC_MA6 d +0.325 [-0.38, +1.03], c 3.36, 16 etiquetas 0 / año 1 +0.0795 "
    "[-0.029, +0.188]"
)
