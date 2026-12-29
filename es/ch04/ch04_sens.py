"""Capítulo 4, variación: verificaciones que A0 también registró para Q4
(costo 0.10% y 0.50%, bloque medio de 12 meses).

Q4, muestra S1_BTC, B=1999, se omiten los primeros 12 meses (warm=12). Las
pruebas de costo usan los índices principales. Origen: DIGITAL_ROOT.
No escribe nada.
"""

import os
import sys
import tempfile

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

X, cal, _ = R.sample("S1_BTC")
B, SES = R.B_MAIN, R.QS["Q4"]["sesoi"]
IDX6 = C.sb_index(
    len(X), B, 6.0, C.rng_for(4, 0, 0, 0)
)  # índice S1_BTC del principal
IDX12 = C.sb_index(len(X), B, 12.0, C.rng_for(4, 0, 0, 0))


def run(ccost=C.CCOST, IDX=IDX6):
    P, names, pairs = Q.q4_ports()
    P = P.copy()
    P[:, 6] = ccost
    d, D, names = Q.sharpe_stats(
        (P, names, pairs), X, cal, IDX, warm=12
    )
    return names, d, C.judge(d, D, SES)


print(
    "%-12s%7s%5s%6s%19s%19s"
    % ("caso", "c", "et", "excl0", "intervalo M_w5", "intervalo M_w3")
)
for tag, kw in (
    ("principal", {}),
    ("costo 0.10%", dict(ccost=0.001)),
    ("costo 0.50%", dict(ccost=0.005)),
    ("bloque 12", dict(IDX=IDX12)),
):
    names, d, j = run(**kw)
    lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
    ex0 = int(((hi < 0) | (lo > 0)).sum())
    cells = []
    for k in ("M_w5", "M_w3"):
        i = names.index(k)
        cells.append(f"[{lo[i]:+.3f}, {hi[i]:+.3f}]")
    marg = np.abs(d) - j["c"] * j["s"] - SES
    print(
        "%-12s%7.3f%5d%6d%19s%19s"
        % (
            tag,
            j["c"],
            int((j["label"] != 0).sum()),
            ex0,
            cells[0],
            cells[1],
        )
    )
    print(
        "    margen hasta la vara (mejor celda): %+.3f"
        % marg.max()
    )
    if tag in ("costo 0.10%", "costo 0.50%"):
        m = [d[names.index(f"M_{Q.wtag(w)}")] for w in Q.W6]
        print(
            "    regla mensual, d con seis pesos:",
            " ".join(f"{x:+.3f}" for x in m),
        )
