"""Chapter 6, real data: rerun the halving years (Q6a) and trend rules against random timing (Q6b),
compare with the stored results (results8/main/Q6a, Q6b), and print values that are not stored.

Set DIGITAL_ROOT to the book8_digital_asset folder. Nothing is written there.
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
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import questions8 as Q  # noqa: E402

t0 = time.time()
RES = os.path.join(ROOT_ENV, "results8", "main")


def stored(qid, sn, name):
    with open(
        os.path.join(RES, qid, sn, name + ".json"), encoding="utf-8"
    ) as f:
        return json.load(f)


p = R.panel()
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
X, dt = Xs["S1_BTC"], dates["S1_BTC"]

# 1) halving years: months and mean monthly log return by year after a halving
ph = Q.phases(dt)
lr = np.log1p(X[:, 3])
print(
    f"Bitcoin sample {dt[0]:%Y-%m} to {dt[-1]:%Y-%m}, {len(X)} months. Halvings {Q.HALVINGS}"
)
print("year  months  mean log return     other months  gap")
for k in (1, 2, 3, 4):
    inn = ph == k
    yrs = sorted({d.year for d in dt[inn]})
    print(
        f" {k}    {int(inn.sum()):4d}     {lr[inn].mean():+.4f}        {lr[~inn].mean():+.4f} "
        f"  {lr[inn].mean() - lr[~inn].mean():+.4f}   ({yrs[0]}~{yrs[-1]})"
    )
starts = [
    dt[i]
    for i in range(len(dt))
    if ph[i] == 1 and (i == 0 or ph[i - 1] != 1)
]
print(
    "Months in which a year 1 began:",
    ", ".join(f"{d:%Y-%m}" for d in starts),
)

# 2) reproduce Q6a
res = R.stats(
    "Q6a",
    Xs,
    cals,
    dates,
    R.B_MAIN,
    C.rng_for(R.QS["Q6a"]["qi"], 0, 0, 0),
)
J, fin = R.labels_for("Q6a", res, Xs)
j = J["S1_BTC"]
D = res["S1_BTC"][1]
print(
    f"\nQ6a rerun (yardstick {R.QS['Q6a']['sesoi']} a month, B={R.B_MAIN}): c = {j['c']:.4f}"
)
print(
    "phase   d        s       interval          label resample med. gap to stored d"
)
for i, nm in enumerate(res["S1_BTC"][2]):
    sv = stored("Q6a", "S1_BTC", nm)
    print(
        f"{nm}  {j['d'][i]:+.4f}  {j['s'][i]:.4f}  [{j['d'][i] - j['c'] * j['s'][i]:+.3f}, "
        f"{j['d'][i] + j['c'] * j['s'][i]:+.3f}]  {fin[i][0]:+d}    {np.median(D[:, i]):+.4f} "
        f"     {abs(j['d'][i] - sv['d']):.1e}"
    )

# 3) reproduce Q6b: one shared stream of uniforms (1999 x 142)
res = R.stats(
    "Q6b",
    Xs,
    cals,
    dates,
    R.B_MAIN,
    C.rng_for(R.QS["Q6b"]["qi"], 0, 0, 0),
)
J, fin = R.labels_for("Q6b", res, Xs)
j = J["S1"]
d, D, names = res["S1"]
print(
    f"\nQ6b rerun (yardstick {R.QS['Q6b']['sesoi']}, {R.B_MAIN} controls, switch cost {C.CCOST:.1%}): c = "
    f"{j['c']:.4f}"
)
print(
    "rule          share  p01   p10   switches  rule SR  ctl med.  hold SR   d=rule-med  interval       gap to stored"
)
rng = C.rng_for(R.QS["Q6b"]["qi"], 0, 0, 0)
U = rng.random(
    (R.B_MAIN, max(len(Xs["S1_BTC"]), len(Xs["S1_ETH"])))
)
k = 0
mx = 0.0
for asset, Xa, col in (
    ("BTC", Xs["S1_BTC"], 3),
    ("ETH", Xs["S1_ETH"], 4),
):
    r, tb = Xa[:, col], Xa[:, 2]
    n, warm = len(r), 12
    bh = Q._sh(
        Q._timed(r, tb, np.ones(n), warm, C.CCOST), tb, warm, n
    )
    for kind, nm in ((0, "MA"), (1, "TSMOM")):
        for L in (3, 6, 9, 12):
            pos = Q._rule_pos(r, kind, L, warm)
            s_rule = Q._sh(
                Q._timed(r, tb, pos, warm, C.CCOST), tb, warm, n
            )
            ctl = np.empty(R.B_MAIN)
            Q._controls(r, tb, pos, warm, U[:, :n], C.CCOST, ctl)
            w = pos[warm:]
            pi = w.mean()
            p01 = np.sum((w[:-1] == 0) & (w[1:] == 1)) / max(
                np.sum(w[:-1] == 0), 1
            )
            p10 = np.sum((w[:-1] == 1) & (w[1:] == 0)) / max(
                np.sum(w[:-1] == 1), 1
            )
            sw = int(np.sum(np.abs(np.diff(pos[warm - 1 :]))))
            sv = stored("Q6b", "S1", f"{asset}_{nm}{L}")
            mx = max(
                mx, abs(d[k] - sv["d"]), abs(j["s"][k] - sv["s"])
            )
            print(
                f"{asset + '_' + nm + str(L):12s}  {pi:.2f}   {p01:.2f}  {p10:.2f}   {sw:3d}  "
                f"   {s_rule:+.3f}     {np.median(ctl):+.3f}    {bh:+.3f}    {d[k]:+.3f}   "
                f"[{d[k] - j['c'] * j['s'][k]:+.2f}, {d[k] + j['c'] * j['s'][k]:+.2f}]  "
                f"{abs(d[k] - sv['d']):.1e}"
            )
            k += 1
print(
    f"Largest gap to stored d, s: {mx:.1e}; labels {sorted(set(int(f[0]) for f in fin))}"
)
print(f"Elapsed {time.time() - t0:.1f} s")
