"""Capítulo 11, pruébelo: el cálculo de ventanas de Argentina
(latam8.py:158-166) con datos SINTÉTICOS.

Solo biblioteca estándar. El tipo de cambio, los precios y la tasa son
sintéticos (115 meses), no datos de Argentina. La inflación es de cerca
de 3.5% al mes; el tipo de cambio va algo detrás y a veces salta de
golpe (devaluación); la tasa de depósito va algo por debajo de la
inflación.
"""

import random
import statistics
import sys

H = [12, 36]
LOSS = [0.0, 0.10]
COST = [0.005, 0.03]


def synth(rng, n=115):
    fx, cpi, bad = [15.0], [100.0], []
    for t in range(n):
        infl = max(rng.gauss(0.035, 0.015), 0.0)
        jump = (
            0.5 if rng.random() < 0.03 else 0.0
        )  # 3% al mes: salto de +50%
        fx.append(
            fx[-1] * (1 + infl - 0.008 + rng.gauss(0, 0.02) + jump)
        )
        cpi.append(cpi[-1] * (1 + infl))
        bad.append(
            max((infl - 0.004) * 12 * 100 + rng.gauss(0, 3), 5.0)
        )  # % al año, algo bajo la inflación
    bad.append(bad[-1])
    return fx[:n], cpi[:n], bad[:n]


def cell(fx, cpi, bad, h, L, c):
    R_dep, R_stb, R_cash = [], [], []
    n = len(fx)
    for s in range(0, n - h):
        if s == 0:
            continue
        e = s + h
        infl = cpi[e] / cpi[s]
        dep = 1.0
        for k in range(s, e):
            dep *= 1 + bad[k] / 100.0 / 12.0
        dep /= infl
        cash = fx[e] / fx[s] / infl
        stb = (1 - c) ** 2 * (1 - L) * fx[e] / fx[s] / infl
        R_dep.append(dep - 1)
        R_stb.append(stb - 1)
        R_cash.append(cash - 1)
    share = lambda a, b: sum(
        1 for x, y in zip(a, b) if x > y
    ) / len(a)
    return (
        len(R_dep),
        sum(1 for x in R_dep if x < 0) / len(R_dep),
        share(R_stb, R_dep),
        share(R_cash, R_dep),
        statistics.median(R_dep),
    )


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    print(
        "A mano (caso de latam8.tests): precios x2, cambio x2, sin costo,\n"
        "tasa 0"
    )
    print(
        f"  stablecoin real {(1 - 0) ** 2 * (1 - 0) * 2 / 1 / 2 - 1:+.0%},"
        f" depósito a tasa cero real {1 / 2 - 1:+.0%}"
    )
    fx, cpi, bad = synth(random.Random(20261008))
    print(
        f"Sintético, 115 meses: precios x{cpi[-1] / cpi[0]:.0f}, "
        f"cambio x{fx[-1] / fx[0]:.0f}"
    )
    print(
        "plazo pérd. costo vent.  dep<0 real  estab>dep  efec>dep  med. dep"
    )
    for h in H:
        for L in LOSS:
            for c in COST:
                n, neg, sb, cb, med = cell(fx, cpi, bad, h, L, c)
                print(
                    f"{h:>3}  {L * 100:4.0f}%  {c * 100:4.1f}%  {n:>5} "
                    f" {neg * 100:9.1f}%  {sb * 100:11.1f}%  {cb * 100:8.1f}% "
                    f" {med * 100:7.1f}%"
                )
    print(
        "Equilibrio: la stablecoin gana si el efectivo supera al depósito\n"
        "por 1/((1-c)^2 (1-L))"
    )
    for L in LOSS:
        for c in COST:
            print(
                f"  c={c * 100:.1f}%, L={L * 100:.0f}% →"
                f" {1 / ((1 - c) ** 2 * (1 - L)):.4f}x"
            )


if __name__ == "__main__":
    main()
