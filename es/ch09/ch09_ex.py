"""Comprobación de ejercicios del capítulo 9 (solo biblioteca
estándar: los cálculos a mano rehechos en código)."""

import math
import sys

sys.stdout.reconfigure(encoding="utf-8")

# Ej. 1: probabilidad anual p repartida en p/12 al mes; prob. de al
# menos una falla en 120 (o 240) meses
print("Ej. 1  prob. de al menos una falla")
for p in (0.005, 0.01, 0.02, 0.05):
    print(
        f"  {p * 100:g}% al año: 10a {(1 - (1 - p / 12) ** 120) * 100:5.1f}%   20a"
        f" {(1 - (1 - p / 12) ** 240) * 100:5.1f}%"
    )

# Ej. 2: número de fallas (binomial, n=120, q=0.02/12)
print("Ej. 2  fallas teóricas en 10 años con 2% al año")
n, q = 120, 0.02 / 12
for k in range(4):
    print(
        f"  {k}x: {math.comb(n, k) * q ** k * (1 - q) ** (n - k) * 100:6.2f}%"
    )

# Ej. 3: una falla según el peso de la porción (x mediana D1)
print(
    "Ej. 3  razón tras una falla = (1 - peso entonces) x 0.9983"
)
for s in (0.05, 0.06, 0.07, 0.0728):
    print(f"  porción {s * 100:.2f}%: {(1 - s) * 0.9983:.4f}")

# Ej. 4: E2 frente a E1. 0.13 pp de comisión sobre 5%, 10 años
print("Ej. 4  estimación de E2/E1")
approx = 1 + 0.05 * (0.0025 - 0.0012) * 10
print(
    f"  1 + 0.05 x 0.0013 x 10 = {approx:.5f} (guardado 1.00070)"
)
