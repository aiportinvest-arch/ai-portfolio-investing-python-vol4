"""Capítulo 7, pruébelo: cuadrícula de pérdida de la paridad (prob. x
pérdida), probabilidad de equilibrio y dos riesgos con igual pérdida
esperada.

Supuestos multiplicados y una simulación sintética; no usa precios de
stablecoins ni su historia. El 3.81% de las letras del Tesoro es el
valor guardado del libro (2025-07 a 2026-06), puesto como constante.
"""

import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
random.seed(20261008)
PS = (
    0.005,
    0.02,
    0.05,
)  # prob. de romper la paridad en un año (desc8.q7)
LS = (0.03, 0.10, 0.30, 0.90)  # parte perdida si se rompe
TB12 = (
    0.03808  # libro: letras del Tesoro, últimos 12 meses
)

# 1) cuadrícula: celda = p x L (pérdida anual esperada)
print("p \\ pérd.  " + "".join(f"{L:>9.0%}" for L in LS))
for p in PS:
    print(f"  {p:5.1%}  " + "".join(f"{p * L:9.3%}" for L in LS))
worst = max(p * L for p in PS for L in LS)
n_over = sum(1 for p in PS for L in LS if p * L > TB12)
print(
    f"Celdas sobre las letras ({TB12:.2%}): {n_over}; "
    f"peor celda {worst:.1%} ({worst / TB12:.0%} de las letras)"
)

# 2) equilibrio: pérdida esperada = letras, p* = TB12 / L
print(
    "Prob. de equilibrio p* = letras / pérdida: "
    + ", ".join(f"pérdida {L:.0%} -> {TB12 / L:.1%}" for L in LS)
)

# 3) tener 10,000 dólares un año (prob. 2%, pérdida 10%)
print(
    f"US$10,000, prob. 2%, pérdida 10%: pérdida esperada "
    f"US${10000 * 0.02 * 0.10:.0f} al año,\n"
    f"  pérdida en un año de ruptura US${10000 * 0.10:.0f}, "
    f"interés de letras US${10000 * TB12:.0f}"
)

# 4) dos riesgos con igual pérdida esperada (0.2% al año),
# 10,000 trayectorias de diez años
for p, L in ((0.02, 0.10), (0.002, 1.00)):
    ends, hit = [], 0
    for _ in range(10000):
        v, broke = 1.0, False
        for year in range(10):
            if random.random() < p:
                v *= 1 - L
                broke = True
        ends.append(v)
        hit += broke
    ends.sort()
    mean_loss = 1 - sum(ends) / len(ends)
    print(
        f"p {p:.1%} L {L:.0%}: 10 años sin ruptura "
        f"{(1 - p) ** 10:.1%} (sim. {1 - hit / 10000:.1%}),\n"
        f"  pérdida media {mean_loss:.2%}, "
        f"pérdida del 1% peor {1 - ends[99]:.0%}"
    )
