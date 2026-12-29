"""Capítulo 22, respuestas (biblioteca estándar).
withdraw_rmd_one es la de ch22_try.py."""
import contextlib
import os
import runpy
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
# oculta la impresión de ch22_try; solo se usan sus funciones
with open(os.devnull, "w", encoding="utf-8") as _n, \
        contextlib.redirect_stdout(_n):
    T = runpy.run_path(
        str(Path(__file__).with_name("ch22_try.py")))
ULT, one = T["ULT"], T["withdraw_rmd_one"]

# 1. 73 años, saldo al cierre del año anterior $500,000
print(f"1) RMD = 500,000 / {ULT[73]} = ${500000 / ULT[73]:,.2f}")
# 2. ese importe omitido
m = 500000 / ULT[73]
print(f"2) impuesto 25% = ${0.25 * m:,.2f}, corregido en dos"
      f" años 10% = ${0.10 * m:,.2f}")
# 3. primera edad en que la parte del saldo pasa de 5%
age = next(a for a in sorted(ULT) if 1 / ULT[a] > 0.05)
print(f"3) edad {age} (divisor {ULT[age]}, {1 / ULT[age]:.2%})")
# 4. ¿la distribución mínima cambia el patrimonio sin impuesto?
#    sin regla = edad 200
for tau in (0.0, 0.22):
    a1, s1, *_ = one(80.0, 0.005, 3.2, tau, rmd_age=73)
    a0, s0, *_ = one(80.0, 0.005, 3.2, tau, rmd_age=200)
    print(f"4) impuesto {tau:.0%}: con regla {a1 + s1:.2f}, sin ella"
          f" {a0 + s0:.2f}, dif. {a1 + s1 - a0 - s0:+.2f}")
