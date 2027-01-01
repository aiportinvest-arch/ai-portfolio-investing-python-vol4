"""Capítulo 3 con datos reales: repite Q3 (ocho celdas de múltiplo de riesgo)
con las funciones originales y compara con lo guardado.

run8.stats y labels_for con la semilla principal rng_for(3, 0, 0, 0)
(no se escribe nada).
Mide además volatilidad y correlación para la fórmula. Origen: DIGITAL_ROOT.
"""

import json
import os
import sys
import tempfile
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "Falta el motor original: lea la salida en out/. (sin DIGITAL_ROOT)"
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


# ---------------------------------------------------------------- 1. reproducir el cálculo principal
res = R.stats(
    "Q3", Xs, cals, dates, R.B_MAIN, C.rng_for(3, 0, 0, 0)
)
J, fin = R.labels_for("Q3", res, Xs)
worst = 0.0
for sn, (d, D, names) in res.items():
    j = J[sn]
    print(
        f"muestra {sn} ({len(Xs[sn])} meses): c = {j['c']:.5f}"
        f"  (guardado {saved(sn, names[0])['c']:.5f})"
    )
    print(
        "  celda     d        s      múlt.   inf(d)  sup(d) et   p_maxT"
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
    f"mayor diferencia absoluta con lo guardado (d, s): {worst:.2e}"
)
print(
    "celdas con etiqueta final 1:",
    [nm for nm, f in zip(res["S1_BTC"][2], fin) if f[0] == 1],
    " notas:",
    sorted(set(f[1] for f in fin)),
)

# ---------------------------------------------------------------- 2. datos de la fórmula
X = Xs["S1_BTC"]
c, p0 = X[:, 3], 0.6 * X[:, 0] + 0.4 * X[:, 1]
sc, s0 = c.std(ddof=1) * 12**0.5, p0.std(ddof=1) * 12**0.5
rho = np.corrcoef(c, p0)[0, 1]
print()
print(
    f"S1_BTC vol. bitcoin {sc:.4f}, vol. 60/40 {s0:.4f}, correlación {rho:.4f}"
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
        f"  peso {w:4.0%}: fórmula {cov_cp / var_p:.4f}  motor {eng:.4f}"
        f"  parte del riesgo {w * (cov_cp / var_p):.3f}"
    )

# ---------------------------------------------------------------- 3. celda de 5% remuestreada
k5 = Q.W8.index(0.05)
Dm = res["S1_BTC"][1][:, k5] + 2
q = np.quantile(Dm, [0.025, 0.5, 0.975])
print()
print(
    f"Celda 5%, múltiplo: 2.5% {q[0]:.2f}, mediana {q[1]:.2f}, 97.5% {q[2]:.2f}"
    f"  -> parte del riesgo {0.05 * q[0]:.1%} ~ {0.05 * q[2]:.1%}"
)
print(
    f"proporción de remuestreos con múltiplo < 2.5: {np.mean(Dm < 2.5):.3f},"
    f" < 2: {np.mean(Dm < 2):.3f}"
)

# ---------------------------------------------------------------- 4. pesos que se desvían
P = np.array([C.port_row(0.95, 0.05, 0, rb) for rb in ("Q", "A")])
for row, nm in zip(P, ("trimestral", "anual")):
    wt = np.empty(len(X))
    v = np.array([row[0], row[1], row[2]])
    for t in range(len(X)):
        wt[t] = v[2] / v.sum()
        v = v * (1 + X[t, [0, 1, 3]])
        m = cals["S1_BTC"][t]
        if (nm == "trimestral" and m % 3 == 2) or (
            nm == "anual" and m == 11
        ):
            v = v.sum() * row[:3]
    print(
        f"rebalanceo {nm}, peso de bitcoin al inicio del mes:"
        f" media {wt.mean():.3f}, máx. {wt.max():.3f}"
    )
