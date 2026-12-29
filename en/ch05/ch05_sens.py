"""Chapter 5 sensitivity: rerun with other stress thresholds, peak start, block length and bitcoin weight.

The sealed design is "10% below the peak since 1934, mean block 6 months, 5% slice". These extra runs
show how far those choices move the results; they do not change the book's verdicts. Needs DIGITAL_ROOT.
"""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"),
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "DIGITAL_ROOT (the book8_digital_asset folder) is not set. Without the engine, read the saved output in out/."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import warnings  # noqa: E402

warnings.filterwarnings(
    "ignore", category=RuntimeWarning
)  # at -20% every resample is NaN, which raises these warnings
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import questions8 as Q  # noqa: E402
import desc8 as Dq  # noqa: E402

SESOI = R.QS["Q5a"]["sesoi"]
B = R.B_MAIN


def run(X, L=R.L_BLOCK):
    """Same order as run8.stats('Q5a'): indices from the same seed, corr_stats, judge, episode rule."""
    rng = C.rng_for(R.QS["Q5a"]["qi"], 0, 0, 0)
    IDX = C.sb_index(len(X), B, L, rng)
    d, D, names = Q.corr_stats(X, IDX)
    j = C.judge(d, D, SESOI)
    lab = j["label"].copy()
    for k, (_, col, _) in enumerate(Q.PAIRS5):
        if Q.episodes(X, col) < 3:
            lab[k] = 0
    return j, lab


p0 = R.panel()
idx = (1 + p0["US_EQ"]).cumprod()
print(
    "(a) Stress threshold and peak start: BTC-stocks gap and interval, labels of four pairs"
)
print(
    "definition                   months  eps.  BTC-stock d [interval]         c      labels"
)
for name, thr, start in (
    ("peak since 1934, -5%", -0.05, None),
    ("peak since 1934, -10% *", -0.10, None),
    ("peak since 1934, -15%", -0.15, None),
    ("peak since 1934, -20%", -0.20, None),
    ("in-sample peak, -10%", -0.10, "2014-09"),
):
    p = p0.copy()
    base = (
        idx
        if start is None
        else (1 + p0["US_EQ"].loc[start + "-01" :])
        .cumprod()
        .reindex(p0.index)
    )
    p["STRESS"] = (base / base.cummax() - 1 <= thr).astype(float)
    X, _, _ = R.sample("S1_BTC", p)
    j, lab = run(X)
    d, s, c = j["d"][0], j["s"][0], j["c"]
    lo, hi = d - c * s, d + c * s
    print(
        f"{name:24s}  {int(X[:, 5].sum()):6d}   {Q.episodes(X, 3):3d}   {d:+.3f}   "
        f"[{lo:+.3f}, {hi:+.3f}]  {c:.2f}   {list(int(x) for x in lab)}"
    )

X, cal, dt = R.sample("S1_BTC", p0)
print(
    "\n(b) Mean block length (sealed: 6 months), same seed, BTC-stocks pair"
)
print("block s       c      interval            NaN share")
for L in (3.0, 6.0, 12.0, 24.0):
    j, lab = run(X, L)
    d, s, c = j["d"][0], j["s"][0], j["c"]
    print(
        f"{L:4.0f}  {s:.4f}  {c:.2f}  [{d - c * s:+.3f}, {d + c * s:+.3f}]  "
        f"{j['nan_frac'][0]:.4f}"
    )

print(
    "\n(c) Where the NaNs come from (1999 resamples, sealed design)"
)
IDX = C.sb_index(len(X), B, R.L_BLOCK, C.rng_for(5, 0, 0, 0))
cnt = np.array([(X[ix, 5] > 0.5).sum() for ix in IDX])
uniq = np.array([len(set(ix[X[ix, 5] > 0.5])) for ix in IDX])
print(
    f"Under 3 stress months: {int((cnt < 3).sum())} / 3 or more but only 1 distinct month (zero variance): "
    f"{int(((cnt >= 3) & (uniq == 1)).sum())}"
)
D = Q.corr_stats(X, IDX)[1]
print(
    f"NaN resamples: {int(np.isnan(D[:, 0]).sum())} = {np.isnan(D[:, 0]).mean():.4f}"
)

print(
    "\n(d) 60/40 by bitcoin weight: max drawdown, longest time under water (quarterly, costs, month-end)"
)
print("weight  max draw.  longest    under at end")
for w in (0.0, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15):
    row = C.port_row(1 - w, w, 0, "Q")
    o = np.empty(len(X))
    C.path_ret(
        X,
        np.arange(len(X)),
        cal,
        *row[:5],
        row[5],
        row[6],
        C.TCOST,
        o,
    )
    dep, ln, un = Dq.dd_stats(o)
    print(f"{w:5.1%}   {dep:+7.1%}   {ln:4d} mo.    {un}")
