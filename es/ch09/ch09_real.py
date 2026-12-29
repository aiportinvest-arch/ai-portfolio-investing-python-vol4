"""Capítulo 9, datos reales: recalcula desc8.q9 sin escribir archivos
y compara con los resultados guardados (results8/main/Q9).

Defina DIGITAL_ROOT (carpeta book8_digital_asset). No escribe allí (la
caché de numba va a una carpeta temporal). desc8.q9 escribe archivos,
así que aquí se repiten las mismas líneas.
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
import desc8 as Dq  # noqa: E402


def run_q9(npaths=20000, T=120, seed=(9, 0, 0, 0), scen=None):
    """Saca los aleatorios en el orden de desc8.py:96-104 (necesario
    para reproducir los valores guardados)."""
    X, _, dates = R.sample("S1_BTC")
    rng = C.rng_for(*seed)
    IDX = C.sb_index(T, npaths, R.L_BLOCK, rng, total=len(X))
    U = rng.random((npaths, T))
    cal = np.arange(T, dtype=np.int64) % 12
    W = {}
    for k, (fee, cc, pf, lf) in (scen or Dq.Q9_SCEN).items():
        W[k] = np.array(
            [
                Dq._q9_path(X, IDX[b], cal, fee, cc, pf, lf, U[b])
                for b in range(npaths)
            ]
        )
    return W, U, X, dates


def main():
    t0 = time.time()
    W, U, X, dates = run_q9()
    print(
        f"Muestra S1_BTC: {dates[0]:%Y-%m} a {dates[-1]:%Y-%m},"
        f" {len(X)} meses.\n20,000 trayectorias x 120 meses"
    )
    base = os.path.join(
        ROOT_ENV, "results8", "main", "Q9", "S1_BTC"
    )
    print(
        "Escenario mediana    pct. 5    riqueza med.  p5  dif. máx."
    )
    for k in Dq.Q9_SCEN:
        ratio = W[k] / W["E1"]
        rec = {
            "median_ratio_vs_E1": float(np.median(ratio)),
            "p05_ratio_vs_E1": float(np.quantile(ratio, 0.05)),
            "median_terminal_wealth": float(np.median(W[k])),
            "p05_terminal_wealth": float(np.quantile(W[k], 0.05)),
        }
        saved = json.load(
            open(os.path.join(base, k + ".json"), encoding="utf-8")
        )
        diff = max(abs(rec[x] - saved[x]) for x in rec)
        print(
            f"{k:<8} {rec['median_ratio_vs_E1']:9.4f} {rec['p05_ratio_vs_E1']:9.4f}"
            f" {rec['median_terminal_wealth']:10.3f} {rec['p05_terminal_wealth']:9.3f} "
            f"  {diff:.1e}"
        )
    # Según el número de fallas (D2, D4). Una falla es un mes con
    # U[b,t] < pf/12, donde caiga en la trayectoria.
    for k in ("D2", "D4"):
        pf = Dq.Q9_SCEN[k][2]
        nf = (U < pf / 12).sum(axis=1)
        ratio = W[k] / W["E1"]
        print(f"{k} según fallas ({pf * 100:g}% al año):")
        for n in range(0, 4):
            m = nf == n
            if m.any():
                print(
                    f"  {n}x  tray. {m.mean() * 100:5.2f}%  mediana"
                    f" {np.median(ratio[m]):.4f}  mín. {ratio[m].min():.4f}"
                )
    r4 = W["D4"] / W["E1"]
    print(
        f"D4, razón bajo 0.95: {np.mean(r4 < 0.95) * 100:.2f}%,"
        f" bajo 0.90: {np.mean(r4 < 0.90) * 100:.2f}%"
    )
    print(
        f"Medianas de D3 y D4 iguales: {np.median(W['D3'] / W['E1']) == np.median(r4)}"
    )
    print(f"Tiempo {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
