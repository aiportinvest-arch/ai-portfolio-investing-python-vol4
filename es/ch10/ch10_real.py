"""Capítulo 10, datos reales: repite tax8.tax_stats y core8.judge en
S1_BTC y compara con los resultados guardados (results8/main/Q10).

Defina DIGITAL_ROOT (carpeta book8_digital_asset). No escribe allí (la
caché de numba va a una carpeta temporal). Misma semilla y orden que la
rama Q10 de run8.stats (rng_for(10,0,0,0) y sb_index(142, 1999, 6)).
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
        "Sin el motor original, lea la salida guardada. (Defina"
        " DIGITAL_ROOT: la carpeta book8_digital_asset.)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import tax8 as T  # noqa: E402

SESOI = R.QS["Q10"]["sesoi"]  # 0.0025


def main():
    t0 = time.time()
    X, cal, dates = R.sample("S1_BTC")
    rng = C.rng_for(R.QS["Q10"]["qi"], 0, 0, 0)
    IDX = C.sb_index(len(X), R.B_MAIN, R.L_BLOCK, rng)
    d, D, names = T.tax_stats(X, cal, IDX)
    J = C.judge(d, D, SESOI)
    print(
        f"Muestra {dates[0]:%Y-%m} a {dates[-1]:%Y-%m}, {len(X)} meses,"
        f" {IDX.shape[0]} remuestreos,\nvara ±{SESOI * 100:.2f}%p,"
        f" c = {J['c']:.4f}"
    )
    base = os.path.join(
        ROOT_ENV, "results8", "main", "Q10", "S1_BTC"
    )
    print(
        "celda     estimado d  intervalo [d-cs, d+cs]  etiq.  dif. guard."
    )
    worst = 0.0
    for i, nm in enumerate(names):
        sv = json.load(
            open(os.path.join(base, nm + ".json"), encoding="utf-8")
        )
        lo, hi = (
            d[i] - J["c"] * J["s"][i],
            d[i] + J["c"] * J["s"][i],
        )
        diff = max(abs(d[i] - sv["d"]), abs(J["s"][i] - sv["s"]))
        worst = max(worst, diff)
        print(
            f"{nm:<10} {d[i] * 100:7.2f}%p  [{lo * 100:6.2f}, {hi * 100:6.2f}]%p  "
            f" {int(J['label'][i]):>2}   {diff:.1e}"
        )
    print(
        f"Máx. dif. de d, s con lo guardado {worst:.1e}; dif. en c"
        f" {abs(J['c'] - sv['c']):.1e}"
    )
    # niveles: crecimiento tras impuestos en la trayectoria real
    S, names2, pairs = T.q10_specs()
    a = np.empty((1, len(S)))
    T.tax_batch(X, np.arange(len(X))[None, :], cal, S, a)
    print(
        "Crecimiento anual tras impuestos, trayectoria real (%):\n"
        "  60/40 -> +5% BTC"
    )
    for k, (i, j) in zip(names2, pairs):
        print(
            f"  {k:<10} {a[0, j] * 100:6.2f} → {a[0, i] * 100:6.2f}"
        )
    # lo que quita el impuesto: caída de T0 a T2
    print("Lo que T2 quita frente a T0 (pp): regla, 60/40, con BTC 5%")
    idx = {k: n for n, k in enumerate(names2)}
    for r in T.TAX_RULES:
        i0, j0 = pairs[idx["T0_" + r]]
        i2, j2 = pairs[idx["T2_" + r]]
        print(
            f"  {r:<7} {(a[0, j0] - a[0, j2]) * 100:5.2f} "
            f" {(a[0, i0] - a[0, i2]) * 100:5.2f}"
        )
    b0 = S[pairs[idx["T2_BAND50"]][1]]
    b1 = S[pairs[idx["T2_BH"]][1]]
    print(
        "¿La base 60/40 de BAND50 es igual a la BH 60/40?:",
        a[0, pairs[idx["T2_BAND50"]][1]]
        == a[0, pairs[idx["T2_BH"]][1]],
        "(con w=0 la banda nunca actúa)",
        b0[:2],
        b1[:2],
    )
    print(f"Tiempo {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
