"""Capítulo 2 con datos reales: repite Q2a (18 celdas de bitcoin) y Q2b
(6 de ether) con las funciones originales y compara con lo guardado.

run8.stats no escribe nada (solo main_run escribe archivos).
La misma semilla del cálculo principal, rng_for(qi, 0, 0, 0).
Origen: DIGITAL_ROOT.
"""

import json
import os
import sys
import tempfile
import time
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
import run8 as R  # noqa: E402

p = R.panel()
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
BASE = os.path.join(ROOT_ENV, "results8", "main")


def saved(qid, sn, nm):
    with open(
        os.path.join(BASE, qid, sn, nm + ".json"), encoding="utf-8"
    ) as fh:
        return json.load(fh)


HEAD = (
    "celda",
    "d",
    "s",
    "inf",
    "sup",
    "req|d|",
    "p_one",
    "p_maxT",
    "et",
    "d guard",
)
for qid in ("Q2a", "Q2b"):
    t0 = time.time()
    ses = R.QS[qid]["sesoi"]
    rng = C.rng_for(R.QS[qid]["qi"], 0, 0, 0)
    res = R.stats(qid, Xs, cals, dates, R.B_MAIN, rng)
    J, fin = R.labels_for(qid, res, Xs)
    print(
        f"== {qid}  vara ±{ses}  B={R.B_MAIN}  ({time.time() - t0:.1f} s)"
    )
    worst = 0.0
    for sn, (d, D, names) in res.items():
        j = J[sn]
        print(
            f"  muestra {sn}: c = {j['c']:.4f}  (guardado {saved(qid, sn, names[0])['c']:.4f})"
        )
        print("  %-7s%7s%7s%8s%8s%8s%8s%8s%4s%8s" % HEAD)
        for i, nm in enumerate(names):
            sv = saved(qid, sn, nm)
            cs = j["c"] * j["s"][i]
            worst = max(
                worst, abs(d[i] - sv["d"]), abs(j["s"][i] - sv["s"])
            )
            if qid == "Q2b" or nm.endswith("_Q") or sn == "S1_BTC":
                print(
                    "  %-7s%+7.3f%7.3f%+8.3f%+8.3f%8.3f%8.4f%8.4f%4d%+8.3f"
                    % (
                        nm,
                        d[i],
                        j["s"][i],
                        d[i] - cs,
                        d[i] + cs,
                        cs + ses,
                        j["p_one"][i],
                        j["p_maxT"][i],
                        int(j["label"][i]),
                        sv["d"],
                    )
                )
    print(
        f"  mayor diferencia absoluta con lo guardado (d, s): {worst:.2e}"
    )
    print(
        "  etiquetas finales (tras la regla de S2):",
        sorted(set((a, b) for a, b in fin)),
    )
    if qid == "Q2a":
        jb = J["S1_BTC"]
        print(
            "  celdas con p_one < 0.05:",
            int((jb["p_one"] < 0.05).sum()),
            " mín. Holm:",
            round(float(jb["holm"].min()), 3),
            " mín. BH:",
            round(float(jb["bh"].min()), 3),
            " mín. p_maxT:",
            round(float(jb["p_maxT"].min()), 4),
        )

# la celda trimestral de 5% a mano: Sharpe anual de dos portafolios
X, cal = Xs["S1_BTC"], cals["S1_BTC"]
P = np.array(
    [C.port_row(1.0, 0, 0, "Q"), C.port_row(0.95, 0.05, 0, "Q")]
)
a = np.empty((1, 2))
C.sharpe_batch(X, np.arange(len(X))[None, :], cal, P, 0, a)
print()
print(
    f"Celda trim. 5%: Sharpe 60/40 {a[0, 0]:.4f}, 95/5 {a[0, 1]:.4f},"
    f" dif. {a[0, 1] - a[0, 0]:.4f}"
)
print(
    "port_row(0.95, 0.05, 0, 'Q') =",
    [round(float(x), 4) for x in P[1]],
)
buf = np.empty(len(X))
C.path_ret(
    X,
    np.arange(len(X)),
    cal,
    *P[1, :4],
    int(P[1, 4]),
    P[1, 5],
    P[1, 6],
    0.0002,
    buf,
)
ex = buf - X[:, 2]
m, s = ex.mean(), ex.std(ddof=1)
sh = m / s * 12**0.5
print(
    f"95/5 exceso medio mensual {m:.5f}, desv. {s:.5f}, x raíz(12) = {sh:.4f}"
)
mix = 0.57 * X[0, 0] + 0.38 * X[0, 1] + 0.05 * X[0, 3]
print(
    f"1.er mes (con costo de compra) {buf[0]:.5f}, mezcla sin costo {mix:.5f}"
)
