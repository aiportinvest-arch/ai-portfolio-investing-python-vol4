"""Capítulo 10, pruébelo: siga con números pequeños un registro FIFO de
lotes y la compensación de diciembre; luego ejecute tax8.tax_path
reescrito en Python puro.

Solo biblioteca estándar. La parte 2 usa rendimientos mensuales
SINTÉTICOS (142 sorteos normales), no datos de mercado.
"""

import random
import sys

REGIMES = {
    "T0": (0.0, 0.0),
    "T1": (0.15, 0.24),
    "T2": (0.238, 0.408),
}  # (largo, corto plazo): tax8.py:12
RULES = {
    "M": 0,
    "Q": 1,
    "A": 2,
    "BAND50": 3,
    "BH": 6,
}  # tax8.py:150 rmap


def sell(lots, head, value, t, gains):
    """tax8._sell: vende `value` de los lotes más antiguos. Un lote es
    [valor actual, costo base, mes de compra]. gains[0] = corto
    plazo, gains[1] = largo plazo."""
    need, h = value, head
    while need > 1e-15 and h < len(lots):
        a = lots[h][0]
        if a <= 1e-18:
            h += 1
            continue
        take = a if a <= need else need
        bas = lots[h][1] * take / a
        gains[1 if t - lots[h][2] >= 12 else 0] += take - bas
        lots[h][0] -= take
        lots[h][1] -= bas
        need -= take
        if lots[h][0] <= 1e-18:
            h += 1
    return h


def december(gains, carry, lt, st):
    """tax8.py:101-113: compensa las ganancias del año, arrastra
    pérdidas y grava. Devuelve (impuesto, nuevo arrastre)."""
    sg, lg = gains[0], gains[1] + carry
    if sg < 0 and lg > 0:
        x = min(-sg, lg)
        sg += x
        lg -= x
    elif lg < 0 and sg > 0:
        x = min(-lg, sg)
        lg += x
        sg -= x
    carry = (
        min(sg, 0.0) + min(lg, 0.0) if (sg < 0 or lg < 0) else 0.0
    )
    return st * max(sg, 0.0) + lt * max(lg, 0.0), carry


def part1():
    print("Parte 1: un registro de lotes a mano")
    lots = [[100.0, 100.0, 0]]  # compra 100 en el mes 0
    for l in lots:
        l[0] *= 1.5  # sube 50% al mes 6 -> 150
    lots.append([50.0, 50.0, 6])  # compra 50 más en el mes 6
    for l in lots:
        l[0] *= 0.8  # baja 20% al mes 11 -> 120, 40
    gains = [0.0, 0.0]
    head = sell(
        lots, 0, 130.0, 11, gains
    )  # vende 130 en el mes 11 (dic)
    print(
        "  Año 1 realizado:",
        {"CP": round(gains[0], 2), "LP": round(gains[1], 2)},
        "\n  lotes que quedan:",
        [[round(a, 2), round(b, 2), m] for a, b, m in lots[head:]],
    )
    for k, (lt, st) in REGIMES.items():
        tax, carry = december(gains, 0.0, lt, st)
        print(f"  {k}: impuesto {tax:.2f}, pérdida arrastrada {carry:.2f}")
    lt, st = REGIMES["T2"]
    tax, carry = december([-15.0, 10.0], 0.0, lt, st)
    print(
        f"  T2, año CP -15, LP +10 -> impuesto {tax:.2f}, "
        f"arrastre {carry:.2f}"
    )
    tax, carry = december([0.0, 8.0], carry, lt, st)
    print(
        f"  T2, año siguiente LP +8 -> impuesto {tax:.3f}, "
        f"arrastre {carry:.2f}"
    )


def tax_path(X, w, rule, prm, lt, st):
    """tax8.tax_path (tax8.py:42-135) en el mismo orden. Devuelve
    el crecimiento anual después de impuestos."""
    n = len(X)
    tgt = [0.6 * (1 - w), 0.4 * (1 - w), w]
    cst = [0.0002, 0.0002, 0.002]
    c0 = sum(tgt[a] * cst[a] for a in range(3))
    lots = [
        (
            [[tgt[a] * (1 - c0), tgt[a] * (1 - c0), 0]]
            if tgt[a] > 0
            else []
        )
        for a in range(3)
    ]
    head = [0, 0, 0]
    gains, carry = [0.0, 0.0], 0.0
    for t in range(n):
        m = t % 12
        for a in range(3):
            for l in lots[a][head[a] :]:
                l[0] *= 1 + X[t][a]
        hv = [
            sum(l[0] for l in lots[a][head[a] :]) for a in range(3)
        ]
        V = sum(hv)
        full = (
            rule == 0
            or (rule == 1 and m % 3 == 2)
            or (rule == 2 and m == 11)
        )
        if rule == 3 and w > 0:
            cw = hv[2] / V
            full = cw < (1 - prm) * w or cw > (1 + prm) * w
        if full:
            buys, cost = [0.0, 0.0, 0.0], 0.0
            for a in range(3):
                dlt = tgt[a] * V - hv[a]
                cost += abs(dlt) * cst[a]
                if dlt < 0:
                    head[a] = sell(lots[a], head[a], -dlt, t, gains)
                else:
                    buys[a] = dlt
            tb = sum(buys)
            for a in range(3):
                if buys[a] > 0:
                    v = buys[a] - cost * buys[a] / tb
                    lots[a].append([v, v, t])
        if m == 11 and (lt > 0 or st > 0):
            tax, carry = december(gains, carry, lt, st)
            gains[0] = gains[1] = 0.0
            if tax > 0:
                hv2 = [
                    sum(l[0] for l in lots[a][head[a] :])
                    for a in range(3)
                ]
                V2 = sum(hv2)
                for a in range(3):
                    if hv2[a] > 0:
                        head[a] = sell(
                            lots[a],
                            head[a],
                            tax * hv2[a] / V2,
                            t,
                            gains,
                        )
    V = 0.0
    for a in range(3):
        for l in lots[a][head[a] :]:
            V += l[0]
            gains[1] += l[0] - l[1]
    if lt > 0 or st > 0:
        V -= lt * max(gains[0] + gains[1] + carry, 0.0)
    return V ** (12.0 / n) - 1


def part2():
    rng = random.Random(20261008)
    X = [
        (
            rng.gauss(0.008, 0.043),
            rng.gauss(0.003, 0.020),
            max(rng.gauss(0.040, 0.220), -0.9),
        )
        for _ in range(142)
    ]
    print(
        "Parte 2: una trayectoria sintética de 142 meses; crecimiento"
        " anual\ndespués de impuestos de 60/40 + 5% bitcoin menos 60/40"
        " (pp)"
    )
    print("  régimen  " + "".join(f"{r:>9}" for r in RULES))
    for k, (lt, st) in REGIMES.items():
        row = []
        for r, code in RULES.items():
            d = tax_path(X, 0.05, code, 0.5, lt, st) - tax_path(
                X, 0.0, code, 0.5, lt, st
            )
            row.append(d * 100)
        print(f"  {k:<7}" + "".join(f"{v:9.2f}" for v in row))
    print("  Crecimiento anual del 60/40 solo, tras impuestos (%):")
    for k, (lt, st) in REGIMES.items():
        print(
            f"  {k:<7}"
            + "".join(
                f"{tax_path(X, 0.0, c, 0.5, lt, st) * 100:9.2f}"
                for c in RULES.values()
            )
        )
    same = tax_path(X, 0.0, 3, 0.5, 0.238, 0.408) == tax_path(
        X, 0.0, 6, 0.5, 0.238, 0.408
    )
    print("  Con w=0, ¿BAND50 es igual a BH?:", same)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    part1()
    part2()
