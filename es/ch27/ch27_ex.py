"""Verificación de ejercicios del capítulo 27: llama en solo lectura a
vi8.withdraw y vl8.path_one y compara con los cálculos a mano.
Todos usan un mundo con rendimiento 0 e inflación 0 (sintético),
80 al inicio y costo de vida S = 3.2033.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch27_ex.py
"""

import os
import sys
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print("Falta DIGITAL_ROOT (carpeta book8_digital_asset).")
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import vi8 as V  # noqa: E402
import vl8 as L  # noqa: E402

S, W0 = 3.2033, 80.0
r0 = np.zeros((1, 360))

# Ej 1: regla de tasa, faltante del año uno y de 30 años
sh, Wf = V.withdraw(np.array([W0]), r0, "rate", S, 0.0, 0.0, 360)
print(
    f"Ej 1  faltante año uno {sh[0, :12].sum():.4f}"
    f" (a mano S − 0.04×80 = {S - 3.2:.4f})"
)
print(
    f"      total 30 años {sh.sum():.2f}, saldo que queda {Wf[0]:.2f}"
)

# Ej 2: años restantes termina en cero por definición
sh, Wf = V.withdraw(np.array([W0]), r0, "finite", S, 0.0, 0.0, 360)
print(
    f"Ej 2  saldo {Wf[0]:.2e},"
    f" cuenta como sin dinero (<=1e-12) {bool(Wf[0] <= 1e-12)}"
)
print(
    f"      faltante total {sh.sum():.2f}"
    f" (a mano 30 × (S − 80/30) = {30 * (S - W0 / 30):.2f})"
)

# Ej 3: impuesto 22%, retiro bruto 1/0.78, se vacía antes
sh, Wf = V.withdraw(np.array([W0]), r0, "finite", S, 0.0, 0.22, 360)
empty = int(np.argmax(sh[0] >= S / 12.0 - 1e-12))
print(
    f"Ej 3  imp. 22%: primer mes sin pago {empty},"
    f" saldo final {Wf[0]:.2e}"
)

# Ej 4: variante G-K, rend. 0: sin recortes los últimos 15
sp, bal = L.path_one("gk", np.zeros(360), np.zeros(360), S)
yearly = [sp[12 * k] / S for k in range(30)]
print(
    "Ej 4  gasto anual ÷ S:",
    " ".join(f"{y:.2f}" for y in yearly[:12]),
    "...",
)
cuts = [
    k for k in range(1, 30) if yearly[k] < yearly[k - 1] - 1e-12
]
print(f"      años con recorte {cuts}, saldo final {bal[-1]:.2f}")
