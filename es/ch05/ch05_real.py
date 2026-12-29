"""Capítulo 5 con datos reales: repite las marcas de estrés (run8.panel), los
episodios (questions8.episodes), la diferencia de correlación (Q5a) y las
caídas (desc8.dd_stats) y compara con lo guardado (results8/main/Q5a, Q5b).

Ponga en DIGITAL_ROOT la carpeta book8_digital_asset. Allí no se escribe nada
(la caché de numba va a una carpeta temporal). desc8.q5b escribe archivos, así
que sus líneas se repiten aquí.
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


# 1) estrés: índice acumulado desde 1934, 10% o más bajo su máximo
p = R.panel()
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
X, dt = Xs["S1_BTC"], dates["S1_BTC"]
st = X[:, 5] > 0.5
print(
    f"Panel {p.index[0]:%Y-%m} a {p.index[-1]:%Y-%m}, {len(p)} meses / muestra bitcoin {dt[0]:%Y-%m} a "
    f"{dt[-1]:%Y-%m}, {len(X)} meses"
)
print(
    f"Meses de estrés: {int(st.sum())}; episodios: col. BTC {Q.episodes(X, 3)}, col. ETH {Q.episodes(X, 4)}"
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
        f"  episodio {dt[a]:%Y-%m} a {dt[b]:%Y-%m}  meses: {b - a + 1:2d}  peor mes vs. máximo "
        f"{ddp.iloc[a:b + 1].min():+.1%}"
    )

# 2) correlación por grupo (no guardada) y reproducción de Q5a
print("\npar           corr. estrés      corr. resto        dif.")
for nm, a, b in Q.PAIRS5:
    ok = np.isfinite(X[:, a]) & np.isfinite(X[:, b])
    r1 = np.corrcoef(X[ok & st, a], X[ok & st, b])[0, 1]
    r0 = np.corrcoef(X[ok & ~st, a], X[ok & ~st, b])[0, 1]
    print(
        f"{nm:12s}  {r1:+.3f} ({int((ok & st).sum())} meses)  {r0:+.3f} "
        f"({int((ok & ~st).sum())} meses)  {r1 - r0:+.3f}"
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
    f"\nQ5a repetida (B={R.B_MAIN}, bloque medio {R.L_BLOCK:g} meses): multiplicador c = {j['c']:.4f}"
)
print(
    "par           d       s       intervalo [d-cs, d+cs] et.  prop. NaN  dif. con d guard."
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
print(f"Mayor diferencia con d, s, c guardados: {mx:.1e}")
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
    f"Estrés en los 1999 remuestreos: mín. {nst.min()}, mediana {int(np.median(nst))}, máx. {nst.max()}, menos de 3 en "
    f"{int((nst < 3).sum())}"
)

# 3) caídas: mismas series y semillas que desc8.q5b (sin escribir)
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
out["US_EQ"] = (X[:, 0], 6.0, "m")
out["US_BOND"] = (X[:, 1], 6.0, "m")
out["60_40"] = (rq["60_40"], 6.0, "m")
out["60_40_plus_5pct_BTC"] = (rq["60_40_plus_5pct_BTC"], 6.0, "m")
print(
    "\nserie                 caída máx. bajo agua   al final   prof. rebarajada 5-95%   igual"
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

# 4) estado al final: True solo si el último tramo es el más largo
print(
    "\nserie                 final vs. máx.   tramo final    más largo  marca"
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
print(f"Tiempo {time.time() - t0:.1f} s")
