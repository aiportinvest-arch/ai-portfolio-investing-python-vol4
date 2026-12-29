"""Capítulo 23, datos reales: la parte del riesgo de una porción de
bitcoin fuera de un fondo de pensión, con rendimientos reales.

El motor no tiene datos de las carteras de los fondos de pensiones de
América Latina. Cada fondo se sustituye por una mezcla de acciones y
bonos de EE. UU. (punto medio de su rango de acciones). No son
rendimientos de fondos chilenos.
Rendimientos mensuales: ce8.panel() (2014-09 a 2026-06, 142 meses).
Parte del riesgo: la fórmula de x8.stat_vec. stat_vec calcula
'60/40 + peso W5', así que se pone el mismo rendimiento base en las
columnas de acciones y bonos y se cambia x8.W5, lo que da la parte de
'base + bitcoin w' (función original tal cual, sin escribir nada).
Defina DIGITAL_ROOT como la carpeta book8_digital_asset.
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

# columnas: 0 acciones 1 bonos 2 letras 3 precios 4 BTC
X, cal, idx = E.panel()
eq, bd, tb, btc = X[:, 0], X[:, 1], X[:, 2], X[:, 4]
print(f"datos mensuales {idx[0]:%Y-%m}~{idx[-1]:%Y-%m},"
      f" {len(X)} meses")


def share_of(base, w):
    """Parte de la varianza y cambio de volatilidad del bitcoin en
    'base (1-w) + bitcoin w', con x8.stat_vec."""
    x8.W5 = w
    Z = np.stack([base, base, btc, btc], -1)
    v = x8.stat_vec(Z)
    return v[4], v[5]


# control: el 60/40 + 5% de bitcoin original (capítulo 3)
x8.W5 = 0.05
v = x8.stat_vec(np.stack([eq, bd, btc, btc], -1))
print(f"control: 60/40 + 5% bitcoin → parte de la varianza"
      f" {v[4]:.1%}, cambio de volatilidad {v[5]:+.2%}p")

FUNDS = {"A": 0.60, "B": 0.425, "C": 0.275, "D": 0.125,
         "E": 0.025}
print("\npensión 90 + fuera 10 (bitcoin q, el resto en letras)")
print("fondo(acc.)  q=5%:parte vol.↑ | q=25%:parte vol.↑ |"
      " q=50%:parte vol.↑")
for f, e in FUNDS.items():
    cells = []
    for q in (0.05, 0.25, 0.50):
        w = 0.10 * q
        pens = e * eq + (1 - e) * bd
        base = (0.90 * pens + 0.10 * (1 - q) * tb) / (1 - w)
        s, dv = share_of(base, w)
        cells.append(f"{s:>6.1%} {dv * 100:>+5.2f}")
    print(f"{f}({e:>5.1%})  " + " | ".join(cells))

# una celda recalculada directamente (fondo C, q=25%)
e, q = FUNDS["C"], 0.25
w = np.array([0.9 * e, 0.9 * (1 - e), 0.1 * (1 - q), 0.1 * q])
R = np.stack([eq, bd, tb, btc], -1)
S = np.cov(R, rowvar=False)
print("\ncomprobación (fondo C, q=25%): parte según la matriz"
      f" de covarianzas {w[3] * (S[3] @ w) / (w @ S @ w):.1%}")
