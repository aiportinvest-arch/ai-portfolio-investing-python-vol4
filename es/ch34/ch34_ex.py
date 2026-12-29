"""Capítulo 34, respuestas de los ejercicios (solo biblioteca estándar).
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")

# Ejercicio 1: ahorro de pensión 8 millones + IRP 2 millones (KRW)
rec = min(min(8_000_000, 6_000_000) + 2_000_000, 9_000_000)
print(f"[1] computa KRW {rec:,}, crédito al 15% KRW {rec * 0.15:,.0f},"
      f"\n    al 12% KRW {rec * 0.12:,.0f}")


# Ejercicio 2: rendimiento cero, patrimonio 80, S = 3.2033, 30 años
def withdraw_fixed(W, r, S, I, tau):
    need = (S - I) / 12.0
    short = []
    for rt in r:
        pay = min(need / (1.0 - tau), W)
        short.append(max(need - pay * (1.0 - tau), 0.0))
        W = (W - pay) * (1 + rt)
    return short, W


S = 3.20329408933592
for I in (0.0, 0.5, 0.8):
    sh, Wf = withdraw_fixed(80.0, [0.0] * 360, S, I * S, 0.22)
    first = next((i for i, x in enumerate(sh) if x > 0), None)
    print(f"[2] ingreso {int(I * 100):2d}%: retiro bruto mensual"
          f" {(S - I * S) / 12 / 0.78:.4f}, saldo a los 30 años {Wf:6.2f},"
          f"\n    primer mes con faltante {first}")

# Ejercicio 3: ganancia de KRW 10 millones fuera de las cuentas cada año
#              durante 10 años (y si la deducción fuera de 50 millones)
for ded in (2_500_000, 50_000_000):
    t = sum(max(10_000_000 - ded, 0) * 0.22 for _ in range(10))
    print(f"[3] deducción KRW {ded:,}: impuesto en 10 años KRW {t:,.0f}")
