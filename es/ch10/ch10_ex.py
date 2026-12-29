"""Comprobación de ejercicios del capítulo 10 (solo biblioteca
estándar). Usa sell y december de ch10_try.py."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ch10_try import REGIMES, december, sell  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

print("Ej. 1  US$10,000 -> vendido en US$25,000, ganancia US$15,000")
for k, (lt, st) in REGIMES.items():
    print(
        f"  {k}: largo plazo US${15000 * lt:,.0f}, "
        f"corto plazo US${15000 * st:,.0f}"
    )

print("Ej. 2  T1: año 1 CP +20, LP -30; año 2 CP +12")
lt, st = REGIMES["T1"]
tax1, carry = december([20.0, -30.0], 0.0, lt, st)
tax2, carry2 = december([12.0, 0.0], carry, lt, st)
print(
    f"  año 1: impuesto {tax1:.2f}, arrastre {carry:.2f}\n"
    f"  año 2: impuesto {tax2:.2f}, arrastre {carry2:.2f}"
)

print(
    "Ej. 3  la vara de 0.25 pp al año compuesta a 30 años"
)
print(f"  1.0025^30 = {1.0025 ** 30:.4f}")

print(
    "Ej. 4  intervalo de T2_Q = d ± c·s (d=0.031275, s=0.013275,\n"
    "       c=2.651495 guardados)"
)
d, s, c = (
    0.03127461925578978,
    0.013275315800909326,
    2.6514954738557788,
)
print(
    f"  [{(d - c * s) * 100:.2f}, {(d + c * s) * 100:.2f}]%p, |d| - c·s ="
    f" {(abs(d) - c * s) * 100:.2f}%p\n  (veredicto si llega a la vara de 0.25%p)"
)

print("Ej. 5  lote comprado en el mes 0, vendido en el mes 11 o 12")
for t in (11, 12):
    g = [0.0, 0.0]
    sell([[110.0, 100.0, 0]], 0, 110.0, t, g)
    print(f"  venta en el mes {t}: corto {g[0]:.1f}, largo {g[1]:.1f}")
