"""Chapter 18 sensitivity: change the withdrawal rate, the belief
(scenario) and the block length.

Uses the first 5,000 lives of the resampling index of the main run
(seed 43; the main run has 20,000). The body is life() of ch18_real.py.
  DIGITAL_ROOT = the book8_digital_asset folder
"""
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch18_real as R  # noqa: E402  (checks DIGITAL_ROOT)
import numpy as np  # noqa: E402

C, E = R.C, R.E
t0 = time.time()
X, cal, idx = E.panel()
n = len(X)
S = R.scenarios(X)
real = S["history"]
lg_b, lg_e = np.log1p(real[:, 3]), np.log1p(real[:, 0])
# two more beliefs: half the extra mean / same compound growth as stocks
half = real.copy()
half[:, 3] = real[:, 3] - 0.5 * (real[:, 3].mean() - real[:, 0].mean())
geo = real.copy()
geo[:, 3] = (1 + real[:, 3]) * np.exp(lg_e.mean() - lg_b.mean()) - 1
S2 = {"history": real, "half": half, "equal_mean": S["equal_mean"],
      "equal_geo": geo}


def geo_y(b):
    return (np.exp(np.log1p(b).mean() * 12) - 1) * 100


print("(a) bitcoin real return by belief: arithmetic (x12) / geometric")
for k, v in S2.items():
    b = v[:, 3]
    print(f"    {k:10s} arith. {b.mean() * 1200:7.2f}%   geom. {geo_y(b):7.2f}%")
print(f"    stocks:    arith. {real[:, 0].mean() * 1200:.2f}%"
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


print("(b) 4 beliefs x weight: ruin (%, 5,000 lives, 4% withdrawal)")
print("    belief      w=0%    5%   10%   15%")
for k, v in ruin_tbl(S2, IDX).items():
    print(f"    {k:10s}  {row(v)}")

print("(c) ruin by withdrawal rate (%, weights 0/5/10/15%)")
for rate in (0.03, 0.04, 0.05):
    t = ruin_tbl(TWO, IDX, rate)
    print(f"    draw {rate * 100:.0f}%: history {row(t['history'])}"
          f" | equal_mean {row(t['equal_mean'])}")

print("(d) ruin by mean block length (%, index redrawn with same seed)")
for L in (3.0, 6.0, 12.0):
    I2 = C.sb_index(720, M, L, C.rng_for(43, 0, 0, 0), total=n)
    t = ruin_tbl(TWO, I2)
    print(f"    L={L:4.0f}: history {row(t['history'])}"
          f" | equal_mean {row(t['equal_mean'])}")
print(f"run time {time.time() - t0:.0f} s")
