"""Capítulo 23, sensibilidad: cambiar el tamaño del dinero fuera de la
pensión (5, 10, 20, 30%) y medir la parte del riesgo del bitcoin.

Mismos datos y fórmula que ch23_real.py (x8.stat_vec). El fondo es
otra vez una mezcla de acciones y bonos de EE. UU. Defina
DIGITAL_ROOT como la carpeta book8_digital_asset.
"""
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"))
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
        os.path.join(ROOT_ENV, "engine8")):
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import ce8 as E  # noqa: E402
import x8  # noqa: E402

X, cal, idx = E.panel()
eq, bd, tb, btc = X[:, 0], X[:, 1], X[:, 2], X[:, 4]


def share(e, out, q):
    w = out * q
    base = ((1 - out) * (e * eq + (1 - e) * bd)
            + out * (1 - q) * tb) / (1 - w)
    x8.W5 = w
    return x8.stat_vec(np.stack([base, base, btc, btc], -1))[4]


print("parte de la varianza del bitcoin: dinero fuera (filas) x"
      " parte q en bitcoin (columnas)")
for f, e in (("A", 0.60), ("E", 0.025)):
    print(f"fondo {f} (acc. {e:.1%})   q=10%   q=25%   q=50%"
          f"   q=100%")
    for out in (0.05, 0.10, 0.20, 0.30):
        cells = "  ".join(f"{share(e, out, q):>6.1%}"
                          for q in (0.10, 0.25, 0.50, 1.0))
        print(f"  fuera {out:>4.0%}:       {cells}")
