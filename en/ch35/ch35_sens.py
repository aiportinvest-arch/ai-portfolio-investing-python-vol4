"""Chapter 35 sensitivity: what moves the difference between the KRW and USD risk multiples.

(1) Split the covariance and variance of the 5% cell into conversion terms.
(2) Shuffle the order of the exchange-rate changes (same variance, correlation
    with the assets removed) and measure the difference again.
(3) Multiply the exchange-rate change by 0 and by 2.
(4) Mean block 3, 6, 12 months, (5) first and second half of the sample: run the
    rule again.
Only block 6 on all 142 months is registered; the rest are 'what if'.
Original functions read-only. Needs DIGITAL_ROOT.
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
                      str(HERE.parent / "_work" / "ch35" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ke8 as K  # noqa: E402

X = K.panel2().to_numpy(float)
n = len(X)
e, b, c, f = X[:, 0], X[:, 1], X[:, 2], X[:, 3]

# (1) decomposition at 5%: x' = (1+x)(1+f)-1 = x + f + x*f
w = 0.05
P = (1 - w) * (0.6 * e + 0.4 * b) + w * c
Pk = (1 - w) * (0.6 * ((1 + e) * (1 + f) - 1) + 0.4 * ((1 + b) * (1 + f) - 1)) \
    + w * ((1 + c) * (1 + f) - 1)
ck = (1 + c) * (1 + f) - 1


def cv(x, y):
    return np.cov(x, y)[0, 1] * 1e4


print("(1) weight 5%, monthly x1e4. KRW return = USD return + f + (product)")
print(f"  cov(BTC, P) USD {cv(c, P):6.2f} | + cov(BTC, f) {cv(c, f):+6.2f}"
      f" + cov(f, P) {cv(f, P):+6.2f} + var(f) {cv(f, f):+6.2f}")
print(f"     sum {cv(c, P) + cv(c, f) + cv(f, P) + cv(f, f):6.2f}"
      f" (actual KRW value with product terms {cv(ck, Pk):6.2f})")
print(f"  var(P)      USD {cv(P, P):6.2f} | + 2cov(f, P) {2 * cv(f, P):+6.2f}"
      f" + var(f) {cv(f, f):+6.2f}")
print(f"     sum {cv(P, P) + 2 * cv(f, P) + cv(f, f):6.2f}"
      f" (actual KRW value {cv(Pk, Pk):6.2f})")


def diff_for(fx):
    Y = X.copy()
    Y[:, 3] = fx
    return K.rm_diff(Y)


names = [f"{x * 100:g}%" for x in K.W8]
print("\n(2)(3) point estimate d (KRW - USD), by weight")
print("  case              " + " ".join(f"{x:>6s}" for x in names))
rows = [("actual f", f), ("f x 0", 0 * f), ("f x 2", 2 * f)]
rs = np.random.default_rng(7)
perm = np.mean([diff_for(f[rs.permutation(n)]) for _ in range(200)], axis=0)
for lab, fx in rows:
    print(f"  {lab:16s}" + " ".join(f"{x:+6.2f}" for x in diff_for(fx)))
print(f"  {'f shuffled x200':16s}" + " ".join(f"{x:+6.2f}" for x in perm))


def run(Y, L):
    m = len(Y)
    rng = C.rng_for(K.Q2, 0, 0, 0)
    d, D = K.stats(2, Y, C.sb_index(m, K.B_MAIN, L, rng))
    j = C.judge(d, D, K.SESOI2)
    lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
    return d, lo, hi, j["c"], j["label"]


print("\n(4)(5) rule run again. cell = d [lo, hi], weights 0.5%, 5%, 15%.")
print("* = registered; v = verdicts, in = cells inside the band")
cases = [("block 3", X, 3.0), ("block 6*", X, 6.0), ("block 12", X, 12.0),
         ("first 71", X[:71], 6.0), ("last 71", X[71:], 6.0)]
for lab, Y, L in cases:
    d, lo, hi, cc, lab_ = run(Y, L)
    cells = " ".join(f"{d[i]:+.2f}[{lo[i]:+.2f},{hi[i]:+.2f}]" for i in (0, 4, 7))
    nb = int(((lo > -0.5) & (hi < 0.5)).sum())
    print(f"  {lab:8s} c={cc:.2f} {cells} v{int((lab_ != 0).sum())} in{nb}")
