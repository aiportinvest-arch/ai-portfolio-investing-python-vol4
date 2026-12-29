"""Chapter 36 sensitivity: how much the local-currency difference depends on the size of
exchange-rate swings and on correlation.

(1) Multiply the exchange-rate change by 0, 2, 4, 8 (a 'what if' imitating
    countries with large swings, as in Chapter 13).
(2) Shuffle the order of the changes to remove only the correlation with bitcoin
    (mean of 200).
(3) Mean block 3, 6, 12 months, (4) first and second half: run the rule again.
Only block 6, 125 months, FX x 1 is registered. Needs DIGITAL_ROOT.
"""
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
if not (DR / "engine8" / "ke8.py").is_file():
    print("Without the original engine, read the output in out/.")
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


print("(1)(2) by FX multiple. cell = difference in points [interval], label")
print("  mult " + "".join(f"{c:>21s}" for c in K.CUR))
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
print("  shuffled (point estimates only, mean of 200) " + "  ".join(
    f"{c} {v:+.2f}" for c, v in zip(K.CUR, np.mean(acc, 0))))

print("\n(3)(4) rule run again (FX x 1). cell = difference in points [interval].")
print("* = registered; v = verdicts, in = cells inside the band")
for lab_, Y, L in (("block 3", X, 3.0), ("block 6*", X, 6.0), ("block 12", X, 12.0),
                   ("first 62", X[:62], 6.0), ("last 63", X[62:], 6.0)):
    d, lo, hi, lab = judge(Y, L)
    nb = int(((lo > -2) & (hi < 2)).sum())
    cells = " ".join(f"{d[i]:+.2f}[{lo[i]:+.1f},{hi[i]:+.1f}]" for i in range(4))
    print(f"  {lab_:8s} {cells} v{int((lab != 0).sum())} in{nb}")
