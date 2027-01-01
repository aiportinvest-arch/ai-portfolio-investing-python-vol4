"""Capítulo 36, sensibilidad: cuánto depende la diferencia en moneda
local del tamaño de los vaivenes del tipo y de la correlación.

(1) Multiplicar el cambio del tipo por 0, 2, 4, 8 (un "qué pasaría si"
    que imita países con grandes vaivenes, como en el capítulo 13).
(2) Barajar el orden de los cambios para quitar solo la correlación con
    bitcoin (media de 200).
(3) Bloque medio de 3, 6 y 12 meses, (4) primera y segunda mitad: correr
    otra vez la regla.
Solo está registrado bloque 6, 125 meses, tipo x 1. Necesita
DIGITAL_ROOT.
"""
import os
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
if not (DR / "engine8" / "ke8.py").is_file():
    print("Sin el motor original, lea la salida en out/.")
    sys.exit(0)
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR",
                      str(HERE.parent / "_work" / "ch36" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ke8 as K  # noqa: E402

X = K.panel1().to_numpy(float)
n = len(X)


def judge(Y, L=6.0, B=K.B_MAIN):
    rng = C.rng_for(K.Q1, 0, 0, 0)
    d, D = K.stats(1, Y, C.sb_index(len(Y), B, L, rng))
    j = C.judge(d, D, K.SESOI1)
    return d * 100, (d - j["c"] * j["s"]) * 100, (d + j["c"] * j["s"]) * 100, j["label"]


print("(1)(2) por múltiplo del tipo. celda = dif. en puntos [intervalo], etiq.")
print("  múlt." + "".join(f"{c:>21s}" for c in K.CUR))
for k in (0, 1, 2, 4, 8):
    Y = X.copy()
    Y[:, 1:] = k * X[:, 1:]
    d, lo, hi, lab = judge(Y)
    cells = "".join(f" {d[i]:+5.1f}[{lo[i]:+5.1f},{hi[i]:+5.1f}]{lab[i]:+d}"
                    for i in range(4))
    print(f"  x{k:<3d}" + cells)
rs = np.random.default_rng(7)
acc = []
for _ in range(200):
    Y = X.copy()
    Y[:, 1:] = X[rs.permutation(n)][:, 1:]
    acc.append(K.vol_diff(Y) * 100)
print("  barajado (solo estim. puntual, media de 200) " + "  ".join(
    f"{c} {v:+.2f}" for c, v in zip(K.CUR, np.mean(acc, 0))))

print("\n(3)(4) regla repetida (tipo x 1). celda = dif. en puntos [intervalo].")
print("* = registrado; v = veredictos, en = celdas dentro de la banda")
for lab_, Y, L in (("bloque 3", X, 3.0), ("bloque 6*", X, 6.0),
                   ("bloque 12", X, 12.0),
                   ("1.os 62", X[:62], 6.0), ("últ. 63", X[62:], 6.0)):
    d, lo, hi, lab = judge(Y, L)
    nb = int(((lo > -2) & (hi < 2)).sum())
    cells = " ".join(f"{d[i]:+.2f}[{lo[i]:+.1f},{hi[i]:+.1f}]" for i in range(4))
    print(f"  {lab_:9s} {cells} v{int((lab != 0).sum())} en{nb}")
