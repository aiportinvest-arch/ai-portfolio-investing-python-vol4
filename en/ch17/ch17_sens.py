"""Chapter 17 sensitivity: change the yardstick, block length, family,
training length and cost, and rerun V6/V7.

The original ce8/core8 functions are used read-only. Module constants
(TRAIN, CC) are changed in memory only.
  DIGITAL_ROOT = the book8_digital_asset folder
"""
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("DIGITAL_ROOT (book8_digital_asset folder) was not found.")
    print("Without the original engine, read the saved output.")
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


# (a) yardstick only: same bootstrap (seed 41, 1999 draws)
rng = C.rng_for(E.QI["V6"], 0, 0, 0)
IDX = C.sb_index(n, E.B_MAIN, E.L_BLOCK, rng)
d, D = E.v6_stats(X, IDX)
print("(a) V6 verdicts by yardstick (of 105 cells)")
for y in [0.0, 0.0025, 0.005, 0.01, 0.02]:
    print(f"    yardstick ±{y * 100:.2f} pts -> {nlab(C.judge(d, D, y)):3d} verdicts")

# (b) mean block length only: same seed, yardstick 0.25 points
print("(b) V6 verdicts by mean block length")
for L in [3.0, 6.0, 12.0, 24.0]:
    I2 = C.sb_index(n, E.B_MAIN, L, C.rng_for(E.QI["V6"], 0, 0, 0))
    j2 = C.judge(*E.v6_stats(X, I2), E.YARD)
    print(f"    L={L:4.0f} months -> {nlab(j2):3d} verdicts, c = {j2['c']:.3f}")

# (c) verdicts with the first registered family of 17 levels
d3, D3 = E.v6_stats(X, IDX, gl=E.GAMMAS)
j3 = C.judge(d3, D3, E.YARD)
nm3 = E.v6_names(E.GAMMAS)
print(f"(c) 17-level family (119 cells): {nlab(j3)} verdicts, c = {j3['c']:.3f}")
for k in ["g8_w5", "g10_w5", "g10_w15"]:
    i = nm3.index(k)
    lo = d3[i] - j3["c"] * j3["s"][i]
    hi = d3[i] + j3["c"] * j3["s"][i]
    print(f"    {k:8s} est. {d3[i] * 100:+5.2f}"
          f" interval [{lo * 100:+6.2f}, {hi * 100:+6.2f}] label {j3['label'][i]}")

# (d) training length out of sample (estimates only)
print("(d) out-of-sample CE - 60/40 by training length (points a year)")
print("    TRAIN  chosen rule: g2, 4, 6.5, 10 | fixed 5%: g2, 4, 6.5, 10")
keep = E.TRAIN
for tr in [36, 48, 60, 84]:
    E.TRAIN = tr
    v = E.v7_one(X[None], cal)[0] * 100
    print(f"    {tr:4d}  " + " ".join(f"{x:+6.2f}" for x in v[:4])
          + " | " + " ".join(f"{x:+6.2f}" for x in v[4:]))
E.TRAIN = keep

# (e) bitcoin one-way cost: V6 estimates, risk aversion 4
print("(e) V6 estimates by bitcoin one-way cost (risk aversion 4)")
keep = E.CC
nm6 = E.v6_names()
zero = np.zeros((1, n), dtype=np.int64)
for cc in [0.0, 0.002, 0.01, 0.02]:
    E.CC = cc
    dz, _ = E.v6_stats(X, zero)
    a, b = dz[nm6.index("g4_w5")] * 100, dz[nm6.index("g4_w15")] * 100
    print(f"    cost {cc * 100:4.1f}% -> w5 {a:+5.2f}, w15 {b:+5.2f}")
E.CC = keep
print(f"run time {time.time() - t0:.0f} s")
