"""Chapter 5, real data: rerun stress flags (run8.panel), episodes (questions8.episodes), the correlation gap
(Q5a) and drawdowns (desc8.dd_stats) and compare with the stored results (results8/main/Q5a, Q5b).

Set DIGITAL_ROOT to the book8_digital_asset folder. Nothing is written there
(the numba cache goes to a temp folder). desc8.q5b writes files, so its lines are repeated here instead.
"""

import json
import os
import sys
import tempfile
import time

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

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import questions8 as Q  # noqa: E402
import desc8 as Dq  # noqa: E402

t0 = time.time()
RES = os.path.join(ROOT_ENV, "results8", "main")


def stored(qid, sn, name):
    with open(
        os.path.join(RES, qid, sn, name + ".json"), encoding="utf-8"
    ) as f:
        return json.load(f)


# 1) stress flags: stock index cumulated since 1934, 10% or more below its peak
p = R.panel()
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
X, dt = Xs["S1_BTC"], dates["S1_BTC"]
st = X[:, 5] > 0.5
print(
    f"Panel {p.index[0]:%Y-%m} to {p.index[-1]:%Y-%m}, {len(p)} months / bitcoin sample {dt[0]:%Y-%m} to "
    f"{dt[-1]:%Y-%m}, {len(X)} months"
)
print(
    f"Stress months: {int(st.sum())}; episodes: BTC column {Q.episodes(X, 3)}, ETH column {Q.episodes(X, 4)}"
)
runs, cur = [], None
for i, s in enumerate(st):
    if s and cur is None:
        cur = i
    if not s and cur is not None:
        runs.append((cur, i - 1))
        cur = None
if cur is not None:
    runs.append((cur, len(st) - 1))
idx = (1 + p["US_EQ"]).cumprod()
ddp = (idx / idx.cummax() - 1).loc[dt]
for a, b in runs:
    print(
        f"  episode {dt[a]:%Y-%m} to {dt[b]:%Y-%m}  {b - a + 1:2d} mo.  deepest month, from peak "
        f"{ddp.iloc[a:b + 1].min():+.1%}"
    )

# 2) correlation by group (not stored) and reproduction of Q5a
print("\npair          stress corr.    other corr.      gap")
for nm, a, b in Q.PAIRS5:
    ok = np.isfinite(X[:, a]) & np.isfinite(X[:, b])
    r1 = np.corrcoef(X[ok & st, a], X[ok & st, b])[0, 1]
    r0 = np.corrcoef(X[ok & ~st, a], X[ok & ~st, b])[0, 1]
    print(
        f"{nm:12s}  {r1:+.3f} ({int((ok & st).sum())} mo.)  {r0:+.3f} "
        f"({int((ok & ~st).sum())} mo.)  {r1 - r0:+.3f}"
    )

res = R.stats(
    "Q5a",
    Xs,
    cals,
    dates,
    R.B_MAIN,
    C.rng_for(R.QS["Q5a"]["qi"], 0, 0, 0),
)
J, fin = R.labels_for("Q5a", res, Xs)
j = J["S1_BTC"]
print(
    f"\nQ5a rerun (B={R.B_MAIN}, mean block {R.L_BLOCK:g} months): simultaneous multiplier c = {j['c']:.4f}"
)
print(
    "pair          d       s       interval [d-cs, d+cs] label NaN share  gap to stored d"
)
mx = 0.0
for i, (nm, _, _) in enumerate(Q.PAIRS5):
    d, s, c = j["d"][i], j["s"][i], j["c"]
    sv = stored("Q5a", "S1_BTC", nm)
    mx = max(
        mx, abs(d - sv["d"]), abs(s - sv["s"]), abs(c - sv["c"])
    )
    print(
        f"{nm:12s} {d:+.4f} {s:.4f}  [{d - c * s:+.3f}, {d + c * s:+.3f}]   {fin[i][0]:+d}    "
        f"{j['nan_frac'][i]:.4f}   {abs(d - sv['d']):.1e}"
    )
print(f"Largest gap to stored d, s, c: {mx:.1e}")
D = res["S1_BTC"][1]
nst = np.array(
    [
        np.sum(X[ix, 5] > 0.5)
        for ix in C.sb_index(
            len(X), R.B_MAIN, R.L_BLOCK, C.rng_for(5, 0, 0, 0)
        )
    ]
)
print(
    f"Stress months inside the 1999 resamples: min {nst.min()}, median {int(np.median(nst))}, max {nst.max()}, under 3 in "
    f"{int((nst < 3).sum())}"
)

# 3) drawdowns: same series and seeds as desc8.q5b (file writing left out)
daily = pd.read_csv(
    os.path.join(ROOT_ENV, "data8", "daily_close.csv"),
    index_col=0,
    parse_dates=True,
)
out = {}
for nm, col, start in (
    ("BTC_daily", "BTC", R.SAMPLES["S1_BTC"]),
    ("ETH_daily", "ETH", R.SAMPLES["S1_ETH"]),
):
    s = daily[col].loc[start + "-01" : R.END + "-30"].dropna()
    out[nm] = (s.pct_change().dropna().to_numpy(), 126.0, "d")
rq = {}
for nm, row in (
    ("60_40", C.port_row(1.0, 0, 0, "Q")),
    ("60_40_plus_5pct_BTC", C.port_row(0.95, 0.05, 0, "Q")),
):
    o = np.empty(len(X))
    C.path_ret(
        X,
        np.arange(len(X)),
        cals["S1_BTC"],
        *row[:5],
        row[5],
        row[6],
        C.TCOST,
        o,
    )
    rq[nm] = o
out["US_EQ"] = (X[:, 0], 6.0, "mo")
out["US_BOND"] = (X[:, 1], 6.0, "mo")
out["60_40"] = (rq["60_40"], 6.0, "mo")
out["60_40_plus_5pct_BTC"] = (rq["60_40_plus_5pct_BTC"], 6.0, "mo")
print(
    "\nseries                max draw.  longest UW  at end     reshuffled 5-95% depth   same as stored"
)
for k, (nm, (r, L, unit)) in enumerate(out.items()):
    depth, length, unrec = Dq.dd_stats(r)
    IDX = C.sb_index(len(r), Dq.B_DESC, L, C.rng_for(6, 0, 0, k))
    bs = np.array([Dq.dd_stats(r[i])[:2] for i in IDX])
    p05, p95 = np.quantile(bs[:, 0], 0.05), np.quantile(
        bs[:, 0], 0.95
    )
    sv = stored("Q5b", "S1_BTC", nm)
    same = (
        abs(depth - sv["max_drawdown"]) < 1e-12
        and length == sv["longest_underwater"]
        and abs(p05 - sv["reshuffle_p05_depth"]) < 1e-12
    )
    print(
        f"{nm:20s}  {depth:+7.1%}  {length:5d}{unit}  {str(bool(unrec)):5s}    [{p05:+.1%}, "
        f"{p95:+.1%}]      {same}"
    )

# 4) state at sample end: the flag is True only if the last spell is also the longest (desc8.py:29)
print(
    "\nseries                end vs. peak     spell at end   longest   flag"
)
for nm, (r, L, unit) in out.items():
    v = np.cumprod(1 + r)
    pk = np.maximum.accumulate(np.concatenate([[1.0], v]))[1:]
    dd = v / pk - 1
    cur = 0
    for x in dd:
        cur = cur + 1 if x < 0 else 0
    dep, ln, un = Dq.dd_stats(r)
    print(
        f"{nm:20s}  {dd[-1]:+8.1%}        {cur:5d}{unit}     {ln:5d}{unit}  {bool(un)}"
    )
print(f"Elapsed {time.time() - t0:.1f} s")
