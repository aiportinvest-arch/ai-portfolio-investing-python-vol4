"""Capítulo 3, pruébelo: el múltiplo de riesgo con la fórmula de dos activos
y otra vez los veredictos con valores guardados.

Solo biblioteca estándar. Sin archivos ni red.
(1) La volatilidad y correlación de bitcoin y 60/40 (de ch03_real.py)
    dan m(w) = cov(c, P) / var(P) con ocho pesos.
(2) Intervalos y etiquetas con d (= m - 2), s y el valor c de la familia.
(3) 120 meses sintéticos: ¿las partes de Euler suman 1? ¿Cómo difieren el
    múltiplo y la razón de volatilidades?
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")
import math
import random
import statistics as st

# ---------------------------------------------------------------- (1) fórmula de dos activos
SC, S0, RHO = (
    0.7191,
    0.0934,
    0.3094,
)  # vol. bitcoin y 60/40, corr. (142 meses)
W8 = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]


def multiple(w, sc=SC, s0=S0, rho=RHO):
    """cov(c, P) / var(P) con P = (1-w)·60/40 + w·BTC."""
    cov_cp = (1 - w) * rho * sc * s0 + w * sc * sc
    var_p = (
        (1 - w) ** 2 * s0 * s0
        + 2 * w * (1 - w) * rho * sc * s0
        + (w * sc) ** 2
    )
    return cov_cp / var_p


print(
    "(1) Fórmula: vol. bitcoin %.3f, vol. 60/40 %.3f, correlación %.3f"
    % (SC, S0, RHO)
)
print("    peso  múltiplo  parte del riesgo (= peso x múltiplo)")
for w in W8:
    m = multiple(w)
    print(f"    {w:5.1%}  {m:5.2f}   {w * m:6.1%}")
peak = max((multiple(k / 1000), k / 1000) for k in range(1, 400))
print(
    "    múltiplo máximo con peso %.1f%% (múltiplo %.2f)"
    % (peak[1] * 100, peak[0])
)

# ---------------------------------------------------------------- (2) veredictos guardados
C_FAM, SESOI = (
    2.44107,
    0.5,
)  # valor de familia guardado (S1_BTC), vara
SAVED = {  # celda: (d, s), de results8/main/Q3/S1_BTC/*.json
    "w0.5": (0.62713, 0.43054),
    "w1": (0.85677, 0.42271),
    "w2": (1.26740, 0.44464),
    "w3": (1.60987, 0.48951),
    "w5": (2.09360, 0.56159),
    "w7.5": (2.37613, 0.56941),
    "w10": (2.40730, 0.51601),
    "w15": (2.09841, 0.36708),
}
print()
print(
    "(2) Veredictos guardados (d = múltiplo - 2, c = %.3f, ±%.1f)"
    % (C_FAM, SESOI)
)
print(
    "    celda   múlt. inf(d)  sup(d)  et   extremo inf. - vara"
)
for k, (d, s) in SAVED.items():
    lo, hi = d - C_FAM * s, d + C_FAM * s
    lab = (1 if d > 0 else -1) if abs(d) - C_FAM * s >= SESOI else 0
    print(
        f"    {k:6s}{d + 2:6.2f}  {lo:+6.2f}  {hi:+6.2f}  {lab:3d}   {lo - SESOI:+6.3f}"
    )

# ---------------------------------------------------------------- (3) datos sintéticos
rng = random.Random(3)
N = 120
eq, bd, bt = [], [], []
for _ in range(N):
    z1, z2, z3 = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
    eq.append(0.007 + 0.042 * z1)
    bd.append(0.002 + 0.018 * z2)
    bt.append(0.03 + 0.20 * (0.3 * z1 + math.sqrt(0.91) * z3))


def cov(a, b):
    ma, mb = st.mean(a), st.mean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (
        len(a) - 1
    )


w = 0.05
P = [
    (1 - w) * (0.6 * e + 0.4 * b) + w * c
    for e, b, c in zip(eq, bd, bt)
]
vp = cov(P, P)
share_e = (1 - w) * 0.6 * cov(eq, P) / vp
share_b = (1 - w) * 0.4 * cov(bd, P) / vp
share_c = w * cov(bt, P) / vp
P0 = [0.6 * e + 0.4 * b for e, b in zip(eq, bd)]
print()
print("(3) Datos sintéticos, 120 meses, 5% de bitcoin")
print(
    f"    varianza: acciones {share_e:.3f}  bonos {share_b:.3f}"
    f"  bitcoin {share_c:.3f}"
    f"  suma {share_e + share_b + share_c:.3f}"
)
print(
    f"    múltiplo de bitcoin {share_c / w:.2f}  /  vol. relativa al 60/40"
    f" {math.sqrt(vp / cov(P0, P0)):.3f}"
)
