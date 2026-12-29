"""Chapter 6 sensitivity: trend rules under other switch costs, comparisons and numbers of controls.

The book used a 0.20% switch cost only; its Appendix C says the promised 0.10% and 0.50% runs were not made.
These are extra runs and do not change the book's verdicts. Needs DIGITAL_ROOT; writes nothing there.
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

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import questions8 as Q  # noqa: E402

SESOI = R.QS["Q6b"]["sesoi"]
Xb, _, _ = R.sample("S1_BTC")
Xe, _, _ = R.sample("S1_ETH")


def trend(cost, B=R.B_MAIN):
    """Like questions8.trend_stats, with the cost as an argument (same seed and stream)."""
    rng = C.rng_for(R.QS["Q6b"]["qi"], 0, 0, 0)
    U = rng.random((B, max(len(Xb), len(Xe))))
    db, Db = Q.trend_one(
        Xb[:, 3], Xb[:, 2], 12, U[:, : len(Xb)], cost
    )
    de, De = Q.trend_one(
        Xe[:, 4], Xe[:, 2], 12, U[:, : len(Xe)], cost
    )
    return np.concatenate([db, de]), np.concatenate([Db, De], 1)


names = [f"BTC_{x}" for x in Q.TR_RULES] + [
    f"ETH_{x}" for x in Q.TR_RULES
]
print(
    "(a) d = rule Sharpe minus control median, by switch cost (yardstick 0.10, 16-rule intervals)"
)
rows = {}
for cost in (0.0, 0.001, 0.002, 0.005, 0.01):
    d, D = trend(cost)
    j = C.judge(d, D, SESOI)
    rows[cost] = (d, j)
print("rule         " + "".join(f" cost{c:.1%}" for c in rows))
for i, nm in enumerate(names):
    print(
        f"{nm:12s} "
        + "".join(f"   {rows[c][0][i]:+.3f}" for c in rows)
    )
print(
    "c           "
    + "".join(f"    {rows[c][1]['c']:.2f} " for c in rows)
)
print(
    "verdicts     "
    + "".join(
        f"      {int(np.abs(rows[c][1]['label']).sum())}   "
        for c in rows
    )
)

print(
    "\n(b) Compared with buy-and-hold instead: rule Sharpe minus hold Sharpe (cost 0.20%, point only)"
)
for asset, X, col in (("BTC", Xb, 3), ("ETH", Xe, 4)):
    r, tb = X[:, col], X[:, 2]
    n = len(r)
    bh = Q._sh(Q._timed(r, tb, np.ones(n), 12, C.CCOST), tb, 12, n)
    out = []
    for kind, nm in ((0, "MA"), (1, "TSMOM")):
        for L in (3, 6, 9, 12):
            pos = Q._rule_pos(r, kind, L, 12)
            out.append(
                f"{nm}{L} {Q._sh(Q._timed(r, tb, pos, 12, C.CCOST), tb, 12, n) - bh:+.3f}"
            )
    print(f"{asset} (hold {bh:.3f}): " + ", ".join(out))

print(
    "\n(c) Number of controls (sealed: 1999): c and the BTC_MA6 interval"
)
for B in (499, 1999, 4999):
    d, D = trend(C.CCOST, B)
    j = C.judge(d, D, SESOI)
    print(
        f"B={B:5d}  c={j['c']:.3f}  BTC_MA6 d={d[1]:+.3f} [{d[1] - j['c'] * j['s'][1]:+.3f}, "
        f"{d[1] + j['c'] * j['s'][1]:+.3f}]"
    )

print(
    "\n(d) Why random holding has a lower Sharpe than always holding: coins matching only the share pi"
)
r, tb = Xb[:, 3], Xb[:, 2]
n = len(r)
rng = np.random.default_rng(1)
for pi in (0.25, 0.5, 0.75, 1.0):
    sh = []
    for b in range(1999):
        pos = (rng.random(n) < pi).astype(float)
        pos[:12] = 0
        sh.append(
            Q._sh(Q._timed(r, tb, pos, 12, C.CCOST), tb, 12, n)
        )
    print(
        f"pi={pi:.2f}  median Sharpe {np.median(sh):+.3f}   (hold x sqrt(pi) = "
        f"{1.017 * np.sqrt(pi):.3f})"
    )
