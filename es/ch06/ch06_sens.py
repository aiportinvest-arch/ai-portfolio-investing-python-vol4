"""Capítulo 6, sensibilidad: reglas de tendencia con otros costos por cambio,
otras comparaciones y otro número de controles.

El libro usó solo un costo de 0.20% por cambio; su Apéndice C dice que las
corridas prometidas con 0.10% y 0.50% no se hicieron. Estas son corridas
adicionales y no cambian los veredictos. Requiere DIGITAL_ROOT; no escribe
nada allí.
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
        "Falta DIGITAL_ROOT (carpeta book8_digital_asset). Sin el motor, lea la salida en out/."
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
    """Como questions8.trend_stats, con el costo como argumento (misma
    semilla y serie)."""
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
    "(a) d = RS de la regla menos mediana de controles, por costo (vara 0.10)"
)
rows = {}
for cost in (0.0, 0.001, 0.002, 0.005, 0.01):
    d, D = trend(cost)
    j = C.judge(d, D, SESOI)
    rows[cost] = (d, j)
print("regla        " + "".join(f"  c.{c:.1%}" for c in rows))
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
    "veredictos   "
    + "".join(
        f"      {int(np.abs(rows[c][1]['label']).sum())}   "
        for c in rows
    )
)

print(
    "\n(b) Contra mantener siempre: RS regla menos RS mantener (costo 0.20%, puntual)"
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
    print(f"{asset} (mantener {bh:.3f}): " + ", ".join(out))

print(
    "\n(c) Número de controles (sellado: 1999): c e intervalo de BTC_MA6"
)
for B in (499, 1999, 4999):
    d, D = trend(C.CCOST, B)
    j = C.judge(d, D, SESOI)
    print(
        f"B={B:5d}  c={j['c']:.3f}  BTC_MA6 d={d[1]:+.3f} [{d[1] - j['c'] * j['s'][1]:+.3f}, "
        f"{d[1] + j['c'] * j['s'][1]:+.3f}]"
    )

print(
    "\n(d) Por qué mantener al azar baja la razón de Sharpe: monedas que solo igualan pi"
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
        f"pi={pi:.2f}  mediana RS {np.median(sh):+.3f}   (mantener x raíz(pi) = "
        f"{1.017 * np.sqrt(pi):.3f})"
    )
