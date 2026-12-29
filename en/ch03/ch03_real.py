"""Chapter 3 on real data: rerun Q3 (eight risk-multiple cells) with the original
functions and compare with stored values.

run8.stats and labels_for with the main-run seed rng_for(3, 0, 0, 0)
(nothing is written).
Also measures volatility and correlation for the formula. Source: DIGITAL_ROOT.
"""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "No original engine: read the output in out/. (DIGITAL_ROOT unset)"
    )
    sys.exit(0)
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba_cache"),
)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import questions8 as Q  # noqa: E402
import run8 as R  # noqa: E402

p = R.panel()
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
BASE = os.path.join(ROOT_ENV, "results8", "main", "Q3")


def saved(sn, nm):
    with open(
        os.path.join(BASE, sn, nm + ".json"), encoding="utf-8"
    ) as fh:
        return json.load(fh)


# ---------------------------------------------------------------- 1. reproduce main run
res = R.stats(
    "Q3", Xs, cals, dates, R.B_MAIN, C.rng_for(3, 0, 0, 0)
)
J, fin = R.labels_for("Q3", res, Xs)
worst = 0.0
for sn, (d, D, names) in res.items():
    j = J[sn]
    print(
        f"sample {sn} ({len(Xs[sn])} months): c = {j['c']:.5f}"
        f"  (stored {saved(sn, names[0])['c']:.5f})"
    )
    print(
        "  cell      d        s      mult.   lo(d)   hi(d)  lab  p_maxT"
    )
    for i, nm in enumerate(names):
        sv = saved(sn, nm)
        worst = max(
            worst, abs(d[i] - sv["d"]), abs(j["s"][i] - sv["s"])
        )
        cs = j["c"] * j["s"][i]
        print(
            f"  {nm:6s}{d[i]:9.5f}{j['s'][i]:9.5f}{d[i] + 2:7.2f}"
            f"{d[i] - cs:+8.2f}{d[i] + cs:+8.2f}"
            f"{int(j['label'][i]):5d}{j['p_maxT'][i]:8.4f}"
        )
print(
    f"largest absolute gap from stored values (d, s): {worst:.2e}"
)
print(
    "cells with final label 1:",
    [nm for nm, f in zip(res["S1_BTC"][2], fin) if f[0] == 1],
    " notes:",
    sorted(set(f[1] for f in fin)),
)

# ---------------------------------------------------------------- 2. formula inputs
X = Xs["S1_BTC"]
c, p0 = X[:, 3], 0.6 * X[:, 0] + 0.4 * X[:, 1]
sc, s0 = c.std(ddof=1) * 12**0.5, p0.std(ddof=1) * 12**0.5
rho = np.corrcoef(c, p0)[0, 1]
print()
print(
    f"S1_BTC bitcoin vol {sc:.4f}, 60/40 vol {s0:.4f}, correlation {rho:.4f}"
)
for w in (0.05, 0.10, 0.15):
    cov_cp = (1 - w) * rho * sc * s0 + w * sc * sc
    var_p = (
        (1 - w) ** 2 * s0**2
        + 2 * w * (1 - w) * rho * sc * s0
        + (w * sc) ** 2
    )
    k = Q.W8.index(w)
    eng = res["S1_BTC"][0][k] + 2
    print(
        f"  weight {w:4.0%}: formula {cov_cp / var_p:.4f}  engine {eng:.4f}"
        f"  risk share {w * (cov_cp / var_p):.3f}"
    )

# ---------------------------------------------------------------- 3. resampled 5% cell
k5 = Q.W8.index(0.05)
Dm = res["S1_BTC"][1][:, k5] + 2
q = np.quantile(Dm, [0.025, 0.5, 0.975])
print()
print(
    f"5% cell resampled multiple: 2.5% {q[0]:.2f}, median {q[1]:.2f}, 97.5% {q[2]:.2f}"
    f"  -> risk share {0.05 * q[0]:.1%} ~ {0.05 * q[2]:.1%}"
)
print(
    f"share of draws with multiple below 2.5: {np.mean(Dm < 2.5):.3f},"
    f" below 2: {np.mean(Dm < 2):.3f}"
)

# ---------------------------------------------------------------- 4. drifted weights
P = np.array([C.port_row(0.95, 0.05, 0, rb) for rb in ("Q", "A")])
for row, nm in zip(P, ("quarterly", "annual")):
    wt = np.empty(len(X))
    v = np.array([row[0], row[1], row[2]])
    for t in range(len(X)):
        wt[t] = v[2] / v.sum()
        v = v * (1 + X[t, [0, 1, 3]])
        m = cals["S1_BTC"][t]
        if (nm == "quarterly" and m % 3 == 2) or (
            nm == "annual" and m == 11
        ):
            v = v.sum() * row[:3]
    print(
        f"{nm} rebalancing, bitcoin weight at month start: mean {wt.mean():.3f},"
        f" max {wt.max():.3f}"
    )
