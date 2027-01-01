"""Verificación de ejercicios del capítulo 28: llama en solo lectura a
core8.sb_index y vi8.level_returns.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch28_ex.py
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
import core8 as C  # noqa: E402
import vi8 as V  # noqa: E402

n = 142
# Ej 1: ¿todos los índices de la 2a mitad en 71-141?
IDX = (
    C.sb_index(
        720, 2000, 6.0, C.rng_for(43, 15, 0, 0), total=n - n // 2
    )
    + n // 2
)
print(f"Ej 1  índice de la 2a mitad mín {IDX.min()}, máx {IDX.max()}")

# Ej 2: ¿cuántos bloques nuevos empiezan en 720 meses?
#       (unión = el índice no avanza +1)
for L in (1.0, 3.0, 6.0, 12.0):
    I = C.sb_index(720, 2000, L, C.rng_for(43, 99, 0, 0), total=n)
    jumps = (np.diff(I, axis=1) % n != 1).sum(1).mean() + 1
    print(
        f"Ej 2  L={L:>4}: bloques nuevos {jumps:6.1f}"
        f" (a mano, cerca de 720/L = {720 / L:.0f})"
    )

# Ej 3: medias reales mensuales de las dos mitades
_, LV, _ = V.level_returns()
for nm, sl in (
    ("1a mitad", slice(0, 71)),
    ("2a mitad", slice(71, n)),
):
    print(
        f"Ej 3  {nm}: acciones {LV['history'][sl, 0].mean():+.3%},"
        f" bonos {LV['history'][sl, 1].mean():+.3%},"
        f" btc(equal) {LV['equal'][sl, 3].mean():+.3%}"
    )
