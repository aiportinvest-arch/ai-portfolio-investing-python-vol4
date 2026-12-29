"""Verificación de ejercicios del capítulo 25: llama a vh8.PATHS y
vh8.port en solo lectura y compara con los cálculos a mano.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch25_ex.py
"""

import os
import sys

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
import vh8 as H  # noqa: E402

t = np.arange(720)
g = np.asarray(H.PATHS["glide10"](t), float)
print(
    "Ej 1  peso glide10, mes 330:",
    round(g[330], 6),
    "| a mano 0.10 × 30/120 =",
    0.10 * 30 / 120,
)

# Ej 2: si el retiro escala con la riqueza, su tamaño no importa
rng = np.random.default_rng(7)
r = rng.normal(0.003, 0.05, (1000, 360))  # sintético


def ruin(W0):
    wd = 0.04 / 12 * W0
    W = W0.copy()
    bad = np.zeros(len(W0), bool)
    for k in range(360):
        W = (W - wd) * (1 + r[:, k])
        bad |= W <= 0
        W = np.where(bad, 0, W)
    return bad


a, b = ruin(np.full(1000, 80.0)), ruin(np.full(1000, 182.0))
print(
    "Ej 2  sin dinero, riqueza 80 y 182:",
    a.mean(),
    b.mean(),
    "| iguales vida por vida:",
    bool((a == b).all()),
)

# Ej 3, 4: con rendimientos 0, port solo resta costos
Z = np.zeros((1, 720, 4))
for pn in ("fixed10", "glide10"):
    rr = H.port(Z, np.asarray(H.PATHS[pn](t), float))[0]
    print(
        f"Ej 3  {pn} costo del primer mes {-rr[0]:.6f}"
        f"\n      a mano 0.0002×0.9 + 0.002×0.1 = {0.0002 * 0.9 + 0.002 * 0.1:.6f}"
    )
    print(
        f"Ej 4  {pn} costo, meses 240-359 {abs(rr[240:360].sum()):.6f}"
        f"\n      a mano (0.002 + 0.0002) × 0.10 = {0.0022 * 0.1:.6f}"
    )
