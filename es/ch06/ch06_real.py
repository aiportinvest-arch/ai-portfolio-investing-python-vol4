"""Capítulo 6 con datos reales: repite los años del halving (Q6a) y las reglas
de tendencia contra el momento al azar (Q6b), compara con lo guardado
(results8/main/Q6a, Q6b) e imprime valores que no se guardan.

Ponga en DIGITAL_ROOT la carpeta book8_digital_asset. Allí no se escribe nada.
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
        "Falta DIGITAL_ROOT (carpeta book8_digital_asset). Sin el motor, lea la salida en out/."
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

# 1) años del halving: meses y rendimiento log. medio por año
ph = Q.phases(dt)
lr = np.log1p(X[:, 3])
print(
    f"Muestra bitcoin {dt[0]:%Y-%m} a {dt[-1]:%Y-%m}, {len(X)} meses. Halvings {Q.HALVINGS}"
)
print("año   meses   rend. log. medio    demás meses   dif.")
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
    "Meses en que empezó un año 1:",
    ", ".join(f"{d:%Y-%m}" for d in starts),
)

# 2) reproducir Q6a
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
    f"\nQ6a repetida (vara {R.QS['Q6a']['sesoi']} al mes, B={R.B_MAIN}): c = {j['c']:.4f}"
)
print(
    "fase    d        s       intervalo         et.  med. remuestreo dif. d guard."
)
for i, nm in enumerate(res["S1_BTC"][2]):
    sv = stored("Q6a", "S1_BTC", nm)
    print(
        f"{nm}  {j['d'][i]:+.4f}  {j['s'][i]:.4f}  [{j['d'][i] - j['c'] * j['s'][i]:+.3f}, "
        f"{j['d'][i] + j['c'] * j['s'][i]:+.3f}]  {fin[i][0]:+d}    {np.median(D[:, i]):+.4f} "
        f"     {abs(j['d'][i] - sv['d']):.1e}"
    )

# 3) reproducir Q6b: una sola serie de uniformes (1999 x 142)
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
    f"\nQ6b repetida (vara {R.QS['Q6b']['sesoi']}, {R.B_MAIN} controles, costo por cambio {C.CCOST:.1%}): c = "
    f"{j['c']:.4f}"
)
print(
    "regla         parte  p01   p10   cambios   RS regla med. ctl  RS mant.  d=regla-med intervalo      dif. guard."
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
    f"Mayor diferencia con d, s guardados: {mx:.1e}; etiquetas {sorted(set(int(f[0]) for f in fin))}"
)
print(f"Tiempo {time.time() - t0:.1f} s")
