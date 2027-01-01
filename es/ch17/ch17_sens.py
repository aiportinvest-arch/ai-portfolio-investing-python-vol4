"""Capítulo 17, sensibilidad: cambia vara, longitud de bloque, familia,
entrenamiento y costo, y repite V6/V7.

Usa las funciones de ce8/core8 solo para leer. Las constantes
(TRAIN, CC) cambian solo en memoria.
  DIGITAL_ROOT = carpeta book8_digital_asset
"""
import os
import sys
import tempfile
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("No se encontró DIGITAL_ROOT (carpeta book8_digital_asset).")
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ce8 as E  # noqa: E402

t0 = time.time()
X, cal, idx = E.panel()
n = len(X)


def nlab(j):
    return int((j["label"] != 0).sum())


# (a) solo la vara: mismo bootstrap (semilla 41, 1999)
rng = C.rng_for(E.QI["V6"], 0, 0, 0)
IDX = C.sb_index(n, E.B_MAIN, E.L_BLOCK, rng)
d, D = E.v6_stats(X, IDX)
print("(a) veredictos V6 según la vara (de 105 celdas)")
for y in [0.0, 0.0025, 0.005, 0.01, 0.02]:
    print(f"    vara ±{y * 100:.2f} pts -> {nlab(C.judge(d, D, y)):3d} veredictos")

# (b) solo el bloque medio: misma semilla, vara 0.25
print("(b) veredictos V6 según el bloque medio")
for L in [3.0, 6.0, 12.0, 24.0]:
    I2 = C.sb_index(n, E.B_MAIN, L, C.rng_for(E.QI["V6"], 0, 0, 0))
    j2 = C.judge(*E.v6_stats(X, I2), E.YARD)
    print(f"    L={L:4.0f} meses -> {nlab(j2):3d} veredictos, c = {j2['c']:.3f}")

# (c) veredictos con la primera familia de 17 niveles
d3, D3 = E.v6_stats(X, IDX, gl=E.GAMMAS)
j3 = C.judge(d3, D3, E.YARD)
nm3 = E.v6_names(E.GAMMAS)
print(f"(c) familia de 17 niveles (119 celdas): {nlab(j3)} veredictos, c = {j3['c']:.3f}")
for k in ["g8_w5", "g10_w5", "g10_w15"]:
    i = nm3.index(k)
    lo = d3[i] - j3["c"] * j3["s"][i]
    hi = d3[i] + j3["c"] * j3["s"][i]
    print(f"    {k:8s} est. {d3[i] * 100:+5.2f}"
          f" intervalo [{lo * 100:+6.2f}, {hi * 100:+6.2f}] etiqueta {j3['label'][i]}")

# (d) entrenamiento fuera de muestra (solo estimaciones)
print("(d) EC fuera de muestra - 60/40 según entrenamiento (puntos al año)")
print("    TRAIN  regla elegida: g2, 4, 6.5, 10 | fijo 5%: g2, 4, 6.5, 10")
keep = E.TRAIN
for tr in [36, 48, 60, 84]:
    E.TRAIN = tr
    v = E.v7_one(X[None], cal)[0] * 100
    print(f"    {tr:4d}  " + " ".join(f"{x:+6.2f}" for x in v[:4])
          + " | " + " ".join(f"{x:+6.2f}" for x in v[4:]))
E.TRAIN = keep

# (e) costo por lado de bitcoin: estimaciones V6, aversión 4
print("(e) estimaciones V6 según el costo de bitcoin (aversión 4)")
keep = E.CC
nm6 = E.v6_names()
zero = np.zeros((1, n), dtype=np.int64)
for cc in [0.0, 0.002, 0.01, 0.02]:
    E.CC = cc
    dz, _ = E.v6_stats(X, zero)
    a, b = dz[nm6.index("g4_w5")] * 100, dz[nm6.index("g4_w15")] * 100
    print(f"    costo {cc * 100:4.1f}% -> w5 {a:+5.2f}, w15 {b:+5.2f}")
E.CC = keep
print(f"tiempo {time.time() - t0:.0f} s")
