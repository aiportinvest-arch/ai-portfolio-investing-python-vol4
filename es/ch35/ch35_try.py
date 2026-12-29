"""Capítulo 35, pruébelo usted mismo: ¿cambia el múltiplo de riesgo de
bitcoin cuando los activos de EE. UU. se cuentan en wones (KRW)?

Solo biblioteca estándar. No lee ningún archivo.
(1) Un mes a mano: (1 + 0.10) x (1 + 0.03) - 1 = 13.3%.
(2) Traslado de ke8._rm y ke8.rm_diff.
    múltiplo de riesgo = cov(bitcoin, portafolio) / var(portafolio).
(3) Datos sintéticos (142 meses de números normales, no datos reales):
    cómo dependen el signo y el tamaño de KRW - USD de cómo se mueve el
    tipo de cambio con las acciones.
(4) Un intervalo bootstrap simple (B=300, sin bloques) de la celda de 5%
    frente a la vara 0.5.
"""
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
W8 = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]

# (1) un mes a mano
r_usd, f = 0.10, 0.03
print(f"(1) rendimiento en dólares {r_usd:.0%}, tipo KRW/USD +{f:.0%}"
      f"\n    -> rendimiento en wones {(1 + r_usd) * (1 + f) - 1:.1%}")


def mean(x):
    return sum(x) / len(x)


def rm(e, b, c):
    """Traslado de ke8._rm: portafolio P por peso, cov(c, P) / var(P)."""
    out = []
    mc = mean(c)
    for w in W8:
        P = [(1 - w) * (0.6 * ei + 0.4 * bi) + w * ci for ei, bi, ci in zip(e, b, c)]
        mp = mean(P)
        cp = sum((ci - mc) * (pi - mp) for ci, pi in zip(c, P))
        vp = sum((pi - mp) ** 2 for pi in P)
        out.append(cp / vp)
    return out


def rm_diff(e, b, c, f):
    """Traslado de ke8.rm_diff: convierte los tres activos con
    (1 + r)(1 + f) - 1."""
    k = [lambda r, fi=fi: (1 + r) * (1 + fi) - 1 for fi in f]
    ek = [k[i](x) for i, x in enumerate(e)]
    bk = [k[i](x) for i, x in enumerate(b)]
    ck = [k[i](x) for i, x in enumerate(c)]
    usd, krw = rm(e, b, c), rm(ek, bk, ck)
    return usd, krw, [a - u for a, u in zip(krw, usd)]


rng = random.Random(20261008)
N = 142
e = [rng.gauss(0.009, 0.042) for _ in range(N)]
b = [rng.gauss(0.002, 0.015) for _ in range(N)]
c = [0.03 + 1.6 * (ei - 0.009) + rng.gauss(0, 0.20) for ei in e]
noise = [rng.gauss(0, 0.022) for _ in range(N)]

print("\n(2)(3) 142 meses sintéticos.")
print("      cambio f = beta x (choque de acciones) + ruido (2.2% al mes)")
print("      beta < 0: el won se debilita cuando caen las acciones (f sube).")
for beta in (0.0, -0.2, -0.4):
    fx = [beta * (ei - 0.009) + ni for ei, ni in zip(e, noise)]
    usd, krw, d = rm_diff(e, b, c, fx)
    print(f"\n  beta = {beta:+.1f}")
    print("    peso    múlt. USD  múlt. KRW  diferencia")
    for w, u, k, x in zip(W8, usd, krw, d):
        print(f"   {w * 100:5.1f}%   {u:8.2f}  {k:8.2f}  {x:+7.2f}")

# (4) intervalo bootstrap simple de la celda de 5% (beta = -0.4)
fx = [-0.4 * (ei - 0.009) + ni for ei, ni in zip(e, noise)]
d5 = rm_diff(e, b, c, fx)[2][4]
boot = []
for _ in range(300):
    ix = [rng.randrange(N) for _ in range(N)]
    boot.append(rm_diff([e[i] for i in ix], [b[i] for i in ix],
                        [c[i] for i in ix], [fx[i] for i in ix])[2][4])
boot.sort()
lo, hi = boot[7], boot[292]
inside = "sí" if -0.5 < lo and hi < 0.5 else "no"
print(f"\n(4) beta = -0.4, peso 5%: diferencia {d5:+.2f}, bootstrap simple"
      f"\n    intervalo 95% [{lo:+.2f}, {hi:+.2f}]")
print(f"    ¿veredicto sobre la vara 0.5? {'sí' if lo >= 0.5 or hi <= -0.5 else 'no'}"
      f"\n    ¿todo el intervalo dentro de ±0.5? {inside}")
