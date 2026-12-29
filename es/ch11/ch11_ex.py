"""Comprobación de ejercicios del capítulo 11 (solo biblioteca
estándar; ejemplos hechos a mano y valores guardados que cita el
libro)."""

import sys

sys.stdout.reconfigure(encoding="utf-8")

print("Ej. 1  ventanas: 115 meses (2016-12 a 2026-06), s=1..n-h-1")
n = 115
for h in (12, 36):
    print(f"  {h} meses: {len(range(1, n - h))}")

print(
    "Ej. 2  una prima paralela k constante se cancela en la razón"
)
P0, P1 = 100.0, 180.0
for k in (0.0, 0.5, 1.0):
    print(
        f"  k={k:.1f}: venta/compra = {P1 * (1 + k) / (P0 * (1 + k)):.3f}"
    )
print(
    "  con k=1.0 al comprar, k=0.2 al vender:",
    round(P1 * 1.2 / (P0 * 2.0), 3),
)

print("Ej. 3  BADLAR 20.25% compuesta 12 meses, precios +25%")
dep = (1 + 0.2025 / 12) ** 12
print(f"  nominal x{dep:.4f}, real {dep / 1.25 - 1:+.1%}")

print("Ej. 4  100,000 pesos, depósito a 3 años, mediana real -25.97%")
print(
    f"  poder de compra a los 3 años: {100000 * (1 - 0.2597):,.0f} pesos"
)

print("Ej. 5  múltiplo de equilibrio 1/((1-c)^2 (1-L))")
for L in (0.0, 0.02, 0.10):
    for c in (0.0, 0.005, 0.03):
        print(
            f"  L={L:.0%} c={c:.1%}: {1 / ((1 - c) ** 2 * (1 - L)):.4f}"
        )
