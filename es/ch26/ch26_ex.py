"""Verificación de ejercicios del capítulo 26: llama en solo lectura a
vi8.withdraw y vi8.shortfall_stats y compara con los cálculos a mano.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch26_ex.py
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

# Ej 1: rendimiento 0, riqueza 10, S 1.2 (0.1/mes), 24 meses
r0 = np.zeros((1, 24))
sh, Wf = V.withdraw(
    np.array([10.0]), r0, "fixed", 1.2, 0.0, 0.0, 24
)
print(
    "Ej 1  saldo",
    round(float(Wf[0]), 6),
    "| a mano 10 − 0.1×24 = 7.6 | faltante",
    sh.sum(),
)
sh, Wf = V.withdraw(
    np.array([10.0]), r0, "fixed", 1.2, 0.6, 0.0, 24
)
print(
    "      con ingreso 0.6, saldo",
    round(float(Wf[0]), 6),
    "| a mano 10 − 0.05×24 = 8.8",
)

# Ej 2: estadísticas de faltante a mano
st = V.shortfall_stats(np.array([[0, 1, 1, 0, 2]], float), None)
print("Ej 2 ", st)

# Ej 3: regla fija, faltante solo con la cuenta vacía
rng = np.random.default_rng(3)
r = rng.normal(0.002, 0.04, (2000, 360))  # sintético
sh, Wf = V.withdraw(
    np.full(2000, 60.0), r, "fixed", 3.2, 0.0, 0.0, 360
)
ok = all(
    Wf[i] <= 1e-12 for i in range(2000) if (sh[i] > 1e-12).any()
)
print(
    f"Ej 3  vidas con faltante {(sh > 1e-12).any(1).mean():.3f},"
    f" sin dinero {(Wf <= 1e-12).mean():.3f},"
    f"\n      toda vida con faltante quedó sin dinero: {ok}"
)

# Ej 4: impuesto 22%, rend. 0, riqueza 80, S 3.2: ¿cuánto?
sh, Wf = V.withdraw(
    np.array([80.0]),
    np.zeros((1, 360)),
    "fixed",
    3.2,
    0.0,
    0.22,
    360,
)
print(
    "Ej 4  imp. 22%: meses sin faltante",
    int((sh[0] <= 1e-12).sum()),
    "| a mano 80 ÷ (3.2/12/0.78) =",
    round(80 / (3.2 / 12 / 0.78), 1),
)
sh, Wf = V.withdraw(
    np.array([80.0]),
    np.zeros((1, 360)),
    "fixed",
    3.2,
    0.0,
    0.0,
    360,
)
print(
    "      sin imp.: meses sin faltante",
    int((sh[0] <= 1e-12).sum()),
    "| a mano 80 ÷ (3.2/12) = 300",
)
