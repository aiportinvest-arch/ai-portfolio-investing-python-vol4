"""Capítulo 35, sensibilidad: qué mueve la diferencia entre los
múltiplos de riesgo en KRW y en USD.

(1) Partir la covarianza y la varianza de la celda de 5% en términos de
    conversión.
(2) Barajar el orden de los cambios del tipo (misma varianza, sin la
    correlación con los activos) y medir otra vez la diferencia.
(3) Multiplicar el cambio del tipo por 0 y por 2.
(4) Bloque medio de 3, 6 y 12 meses, (5) primera y segunda mitad de la
    muestra: correr otra vez la regla.
Solo el bloque 6 con los 142 meses está registrado; lo demás es "qué
pasaría si". Funciones originales solo para lectura. Necesita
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
                      str(HERE.parent / "_work" / "ch35" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ke8 as K  # noqa: E402

X = K.panel2().to_numpy(float)
n = len(X)
e, b, c, f = X[:, 0], X[:, 1], X[:, 2], X[:, 3]

# (1) descomposición al 5%: x' = (1+x)(1+f)-1 = x + f + x*f
w = 0.05
P = (1 - w) * (0.6 * e + 0.4 * b) + w * c
Pk = (1 - w) * (0.6 * ((1 + e) * (1 + f) - 1) + 0.4 * ((1 + b) * (1 + f) - 1)) \
    + w * ((1 + c) * (1 + f) - 1)
ck = (1 + c) * (1 + f) - 1


def cv(x, y):
    return np.cov(x, y)[0, 1] * 1e4


print("(1) peso 5%, mensual x1e4. rend. KRW = rend. USD + f + (producto)")
print(f"  cov(BTC, P) USD {cv(c, P):6.2f} | + cov(BTC, f) {cv(c, f):+6.2f}"
      f" + cov(f, P) {cv(f, P):+6.2f} + var(f) {cv(f, f):+6.2f}")
print(f"     suma {cv(c, P) + cv(c, f) + cv(f, P) + cv(f, f):6.2f}"
      f" (valor real en KRW con los productos {cv(ck, Pk):6.2f})")
print(f"  var(P)      USD {cv(P, P):6.2f} | + 2cov(f, P) {2 * cv(f, P):+6.2f}"
      f" + var(f) {cv(f, f):+6.2f}")
print(f"     suma {cv(P, P) + 2 * cv(f, P) + cv(f, f):6.2f}"
      f" (valor real en KRW {cv(Pk, Pk):6.2f})")


def diff_for(fx):
    Y = X.copy()
    Y[:, 3] = fx
    return K.rm_diff(Y)


names = [f"{x * 100:g}%" for x in K.W8]
print("\n(2)(3) estimación puntual d (KRW - USD), por peso")
print("  caso              " + " ".join(f"{x:>6s}" for x in names))
rows = [("f real", f), ("f x 0", 0 * f), ("f x 2", 2 * f)]
rs = np.random.default_rng(7)
perm = np.mean([diff_for(f[rs.permutation(n)]) for _ in range(200)], axis=0)
for lab, fx in rows:
    print(f"  {lab:16s}" + " ".join(f"{x:+6.2f}" for x in diff_for(fx)))
print(f"  {'f barajado x200':16s}" + " ".join(f"{x:+6.2f}" for x in perm))


def run(Y, L):
    m = len(Y)
    rng = C.rng_for(K.Q2, 0, 0, 0)
    d, D = K.stats(2, Y, C.sb_index(m, K.B_MAIN, L, rng))
    j = C.judge(d, D, K.SESOI2)
    lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
    return d, lo, hi, j["c"], j["label"]


print("\n(4)(5) regla repetida. celda = d [lo, hi], pesos 0.5%, 5%, 15%.")
print("* = registrado; v = veredictos, en = celdas dentro de la banda")
cases = [("bloque 3", X, 3.0), ("bloque 6*", X, 6.0),
         ("bloque 12", X, 12.0),
         ("1.os 71", X[:71], 6.0), ("últ. 71", X[71:], 6.0)]
for lab, Y, L in cases:
    d, lo, hi, cc, lab_ = run(Y, L)
    cells = " ".join(f"{d[i]:+.2f}[{lo[i]:+.2f},{hi[i]:+.2f}]" for i in (0, 4, 7))
    nb = int(((lo > -0.5) & (hi < 0.5)).sum())
    print(f"  {lab:9s} c={cc:.2f} {cells} v{int((lab_ != 0).sum())} en{nb}")
