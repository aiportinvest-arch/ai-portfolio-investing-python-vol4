"""Chapter 23, real data: the share of risk of a bitcoin slice
held outside a pension fund, on real monthly returns.

The engine has no holdings data for Latin American pension funds.
So a fund is replaced by a mix of US stocks and bonds (the midpoint
of the fund's equity range). These are not Chilean fund returns.
Monthly returns: ce8.panel() (2014-09 to 2026-06, 142 months).
Risk share: the formula in x8.stat_vec. stat_vec computes
'60/40 + weight W5', so the same base return is put in both the
stock and bond columns and x8.W5 is changed, which gives the share
of 'base + bitcoin w' (original function as is, no file written).
Set DIGITAL_ROOT to the book8_digital_asset folder.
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
    print("Without the original engine, read the saved output.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import ce8 as E  # noqa: E402
import x8  # noqa: E402

# columns: 0 stocks 1 bonds 2 bills 3 prices 4 BTC
X, cal, idx = E.panel()
eq, bd, tb, btc = X[:, 0], X[:, 1], X[:, 2], X[:, 4]
print(f"monthly data {idx[0]:%Y-%m}~{idx[-1]:%Y-%m},"
      f" {len(X)} months")


def share_of(base, w):
    """Variance share and volatility change of bitcoin in
    'base (1-w) + bitcoin w', using x8.stat_vec."""
    x8.W5 = w
    Z = np.stack([base, base, btc, btc], -1)
    v = x8.stat_vec(Z)
    return v[4], v[5]


# check: the original 60/40 + 5% bitcoin (chapter 3)
x8.W5 = 0.05
v = x8.stat_vec(np.stack([eq, bd, btc, btc], -1))
print(f"check: 60/40 + 5% bitcoin → variance share {v[4]:.1%},"
      f" volatility change {v[5]:+.2%}p")

FUNDS = {"A": 0.60, "B": 0.425, "C": 0.275, "D": 0.125,
         "E": 0.025}
print("\npension 90 + outside 10 (bitcoin q of it, rest bills)")
print("fund(equity)  q=5%:share vol.↑ | q=25%:share vol.↑ |"
      " q=50%:share vol.↑")
for f, e in FUNDS.items():
    cells = []
    for q in (0.05, 0.25, 0.50):
        w = 0.10 * q
        pens = e * eq + (1 - e) * bd
        base = (0.90 * pens + 0.10 * (1 - q) * tb) / (1 - w)
        s, dv = share_of(base, w)
        cells.append(f"{s:>6.1%} {dv * 100:>+5.2f}")
    print(f"{f}({e:>5.1%})  " + " | ".join(cells))

# one cell recomputed directly (fund C, q=25%)
e, q = FUNDS["C"], 0.25
w = np.array([0.9 * e, 0.9 * (1 - e), 0.1 * (1 - q), 0.1 * q])
R = np.stack([eq, bd, tb, btc], -1)
S = np.cov(R, rowvar=False)
print("\ncross-check (fund C, q=25%): share from the covariance"
      f" matrix {w[3] * (S[3] @ w) / (w @ S @ w):.1%}")
