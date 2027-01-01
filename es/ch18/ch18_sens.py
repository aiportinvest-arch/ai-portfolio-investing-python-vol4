"""Capítulo 18, sensibilidad: cambia la tasa de retiro, la creencia
(escenario) y la longitud de bloque.

Usa las primeras 5,000 vidas del índice de la corrida principal
(semilla 43; esa corrida tiene 20,000). El cuerpo es life() de ch18_real.py.
  DIGITAL_ROOT = carpeta book8_digital_asset
"""
import os
import sys
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch18_real as R  # noqa: E402  (revisa DIGITAL_ROOT)
import numpy as np  # noqa: E402

C, E = R.C, R.E
t0 = time.time()
X, cal, idx = E.panel()
n = len(X)
S = R.scenarios(X)
real = S["history"]
lg_b, lg_e = np.log1p(real[:, 3]), np.log1p(real[:, 0])
# dos creencias más: mitad del exceso / mismo compuesto que acciones
half = real.copy()
half[:, 3] = real[:, 3] - 0.5 * (real[:, 3].mean() - real[:, 0].mean())
geo = real.copy()
geo[:, 3] = (1 + real[:, 3]) * np.exp(lg_e.mean() - lg_b.mean()) - 1
S2 = {"history": real, "half": half, "equal_mean": S["equal_mean"],
      "equal_geo": geo}


def geo_y(b):
    return (np.exp(np.log1p(b).mean() * 12) - 1) * 100


print("(a) rendimiento real de bitcoin por creencia: aritm. (x12) / geom.")
for k, v in S2.items():
    b = v[:, 3]
    print(f"    {k:10s} arit. {b.mean() * 1200:7.2f}%   geom.  {geo_y(b):7.2f}%")
print(f"    acciones:  arit. {real[:, 0].mean() * 1200:.2f}%"
      f"  geom. {geo_y(real[:, 0]):.2f}%")

M = 5000
IDX = C.sb_index(720, 20000, E.L_BLOCK, C.rng_for(43, 0, 0, 0), total=n)[:M]
WS = (0.0, 0.05, 0.10, 0.15)
TWO = {"history": real, "equal_mean": S["equal_mean"]}


def ruin_tbl(Sx, Ix, rate=0.04):
    return {k: [R.life(v[Ix], w, rate)[0].mean() * 100 for w in WS]
            for k, v in Sx.items()}


def row(v):
    return " ".join(f"{x:5.2f}" for x in v)


print("(b) 4 creencias x peso: ruina (%, 5,000 vidas, retiro de 4%)")
print("    creencia    w=0%    5%   10%   15%")
for k, v in ruin_tbl(S2, IDX).items():
    print(f"    {k:10s}  {row(v)}")

print("(c) ruina según la tasa de retiro (%, pesos 0/5/10/15%)")
for rate in (0.03, 0.04, 0.05):
    t = ruin_tbl(TWO, IDX, rate)
    print(f"    retiro {rate * 100:.0f}%: history  {row(t['history'])}"
          f" | equal_mean {row(t['equal_mean'])}")

print("(d) ruina según el bloque medio (%, índice nuevo, misma semilla)")
for L in (3.0, 6.0, 12.0):
    I2 = C.sb_index(720, M, L, C.rng_for(43, 0, 0, 0), total=n)
    t = ruin_tbl(TWO, I2)
    print(f"    L={L:4.0f}: history {row(t['history'])}"
          f" | equal_mean {row(t['equal_mean'])}")
print(f"tiempo {time.time() - t0:.0f} s")
