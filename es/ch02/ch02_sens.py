"""Capítulo 2, variación: verificaciones registradas en A0 que el libro
original no corrió.

(1) costo cripto de 0.10% y 0.50% (principal 0.20%)
(2) bloque medio 12 (principal 6)
(3) centrado en la media (principal: mediana).  Q2a, muestra S1_BTC, B=1999.
Las pruebas de costo usan los mismos índices del cálculo principal (pareadas).
Origen: DIGITAL_ROOT. Escribe solo en pantalla y en _work/ch02/sens.json.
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

X, cal, _ = R.sample("S1_BTC")
B, SES = R.B_MAIN, R.QS["Q2a"]["sesoi"]
IDX6 = C.sb_index(
    len(X), B, 6.0, C.rng_for(1, 0, 0, 0)
)  # índice S1_BTC del principal
IDX12 = C.sb_index(len(X), B, 12.0, C.rng_for(1, 0, 0, 0))


def run(ccost=C.CCOST, IDX=IDX6, centre="median"):
    P, names, pairs = Q.q2a_ports()
    P = P.copy()
    P[:, 6] = ccost
    d, D, names = Q.sharpe_stats((P, names, pairs), X, cal, IDX, 0)
    return names, d, C.judge(d, D, SES, centre=centre)


CASES = (
    ("principal", {}),
    ("costo 0.10%", dict(ccost=0.001)),
    ("costo 0.50%", dict(ccost=0.005)),
    ("bloque 12", dict(IDX=IDX12)),
    ("media", dict(centre="mean")),
)
out = {}
print(
    "%-12s%7s%8s%18s%7s%9s%8s%8s"
    % (
        "caso",
        "c",
        "w5_Q d",
        "intervalo",
        "et≠0",
        "cercana",
        "margen",
        "d media",
    )
)
for tag, kw in CASES:
    names, d, j = run(**kw)
    k5 = names.index("w5_Q")
    lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
    margin = np.abs(d) - j["c"] * j["s"] - SES
    out[tag] = {
        "names": names,
        "d": d.tolist(),
        "lo": lo.tolist(),
        "hi": hi.tolist(),
        "c": j["c"],
        "label": j["label"].tolist(),
    }
    span = f"[{lo[k5]:+.3f}, {hi[k5]:+.3f}]"
    print(
        "%-12s%7.3f%+8.3f%18s%5d%9s%+8.3f%+8.3f"
        % (
            tag,
            j["c"],
            d[k5],
            span,
            int((j["label"] != 0).sum()),
            names[int(np.argmax(margin))],
            margin.max(),
            d.mean(),
        )
    )
print(
    "margen = máx(|d| - c*s - vara). 0 o más da veredicto."
    " d media: 18 celdas."
)

# cuánto resta el costo a la diferencia de Sharpe, por calendario
base = out["principal"]
for tag in ("costo 0.10%", "costo 0.50%"):
    for rb in ("M", "Q", "A"):
        idx = [
            i
            for i, n in enumerate(base["names"])
            if n.endswith("_" + rb)
        ]
        dd = np.mean([out[tag]["d"][i] - base["d"][i] for i in idx])
        print(
            f"  {tag} vs. 0.20%, cal. {rb}, cambio medio de d (6 pesos): {dd:+.4f}"
        )
wdir = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..",
    "_work",
    "ch02",
)
os.makedirs(wdir, exist_ok=True)
with open(
    os.path.join(wdir, "sens.json"), "w", encoding="utf-8"
) as fh:
    json.dump(out, fh)
