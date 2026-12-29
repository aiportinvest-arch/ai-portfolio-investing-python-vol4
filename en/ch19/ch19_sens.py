"""Chapter 19 sensitivity: compare the mean-variance break-even with a
CRRA certainty-equivalent one, and change sample halves and blocks.

(a) Lower bitcoin's monthly returns by a constant until the CE gain over
    60/40 is 0 (bisection), using ce8.port_ret, logG, ce.
(b) Formula with volatility and correlation of each sample half.
(c) Bootstrap range of the observed excess by block length.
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
P = 0.6 * X[:, 0] + 0.4 * X[:, 1]
b = X[:, 4]
gap_obs = (b.mean() - P.mean()) * 12


def moments(Pp, bb):
    sP = Pp.std(ddof=1) * np.sqrt(12)
    sb = bb.std(ddof=1) * np.sqrt(12)
    return sP, sb, np.corrcoef(Pp, bb)[0, 1]


sP, sb, rho = moments(P, b)


def ce_gain(shift_m, w, g):
    """CE gain (yearly) at weight w with bitcoin lowered by shift_m."""
    Y = X.copy()
    Y[:, 4] = X[:, 4] - shift_m
    r = E.port_ret(Y, [0.0, w])
    c = E.ce(E.logG(r), g)
    return float(c[1] - c[0])


def breakeven(w, g):
    lo, hi = -0.1, 0.2          # search from +10% to -20% a month
    for _ in range(50):
        mid = (lo + hi) / 2
        if ce_gain(mid, w, g) > 0:
            lo = mid
        else:
            hi = mid
    return gap_obs - lo * 12    # excess return at zero gain


print("(a) Break-even excess (points a year): formula vs CE calculation")
print(f"    observed {gap_obs * 100:.1f} pts, formula = g(rho*sb*sP - sP^2)")
print("    risk av.   formula CE w=1%   CE w=5%   CE w=10%")
for g in (2.0, 4.0, 6.5, 10.0):
    f = g * (rho * sb * sP - sP * sP)
    v = [breakeven(w, g) for w in (0.01, 0.05, 0.10)]
    print(f"    {g:6g}  {f * 100:+6.2f}   " + "   ".join(f"{x * 100:+7.2f}" for x in v))

print("(b) Sample halves: vol., corr., break-even at risk aversion 4")
h = n // 2
for name, sl in (("first half", slice(0, h)), ("second half", slice(h, n)), ("full", slice(0, n))):
    a, bb_, r = moments(P[sl], b[sl])
    gp = (b[sl].mean() - P[sl].mean()) * 12
    print(f"    {name} {idx[sl][0]:%Y-%m}~{idx[sl][-1]:%Y-%m}: σP {a * 100:5.2f}%"
          f" σb {bb_ * 100:5.1f}% ρ {r:+.3f}"
          f" -> bar {4 * (r * bb_ * a - a * a) * 100:+6.2f},"
          f" seen {gp * 100:6.1f}")

print("(c) Bootstrap 95% range of observed excess by block (1999 draws)")
for L in (1.0, 3.0, 6.0, 12.0, 24.0):
    I2 = C.sb_index(n, 1999, L, C.rng_for(E.QI["V9"], 0, 0, 0))
    gs = (b[I2].mean(1) - P[I2].mean(1)) * 12
    req = 4 * (rho * sb * sP - sP * sP)
    print(f"    L={L:4.0f}: [{np.quantile(gs, 0.025) * 100:5.1f}, "
          f"{np.quantile(gs, 0.975) * 100:6.1f}], share above RA-4 bar "
          f"{(gs >= req).mean() * 100:5.1f}%")
print(f"run time {time.time() - t0:.0f} s")
