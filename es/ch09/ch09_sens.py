"""Capítulo 9, sensibilidad: repite desc8._q9_path cambiando la
probabilidad y la pérdida de la falla, el costo de la tenencia directa,
un riesgo de falla para el ETF y la semilla.

Todas las comparaciones usan las mismas trayectorias y sorteos de falla;
la base es E1 (comisión 0.25%, sin falla). No escribe en la carpeta
de origen.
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
        "Sin el motor original, lea la salida guardada. (Defina"
        " DIGITAL_ROOT: la carpeta book8_digital_asset.)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402
from ch09_real import run_q9  # noqa: E402

E1 = (0.0025, 0.0002, 0.0, 0.0)


def table(title, scen, seed=(9, 0, 0, 0), npaths=20000):
    W, U, _, _ = run_q9(
        npaths=npaths, seed=seed, scen=dict({"E1": E1}, **scen)
    )
    print(title)
    print(
        "  escenario                       mediana   pct. 5    pct. 1"
    )
    for k in scen:
        r = W[k] / W["E1"]
        print(
            f"  {k:<28} {np.median(r):9.4f} {np.quantile(r, 0.05):9.4f}"
            f" {np.quantile(r, 0.01):9.4f}"
        )


def main():
    # (1) prob. de falla x pérdida (costo de tenencia directa 0.5%)
    s1 = {}
    for pf in (0.0, 0.005, 0.01, 0.02, 0.05):
        for lf in (0.5, 1.0):
            if pf == 0 and lf == 0.5:
                continue
            s1[f"{pf * 100:g}% al año, pérdida {lf * 100:g}%"] = (
                0.0,
                0.005,
                pf,
                lf,
            )
    table("(1) Directa: prob. anual de falla x pérdida", s1)
    for pf in (0.005, 0.01, 0.02, 0.05):
        print(
            f"  {pf * 100:g}% al año: prob. teórica de una falla en 10 años"
            f" {(1 - (1 - pf / 12) ** 120) * 100:.1f}%"
        )
    # (2) costo por lado de la tenencia directa
    s2 = {
        f"directa, por lado {c * 100:g}%": (0.0, c, 0.0, 0.0)
        for c in (0.001, 0.005, 0.01, 0.02)
    }
    table(
        "(2) Directa: costo de negociar por lado (sin falla)", s2
    )
    # (3) dar también falla al ETF (la asimetría omitida)
    s3 = {
        "ETF 0.1% al año, pérd. 100%": (0.0025, 0.0002, 0.001, 1.0),
        "ETF 0.5% al año, pérd. 100%": (0.0025, 0.0002, 0.005, 1.0),
        "directa D2 (0.5%, 100%)": (0.0, 0.005, 0.005, 1.0),
    }
    table(
        "(3) Con falla también para el ETF (mismos sorteos)", s3
    )
    # (4) cuánto se mueve el percentil 5 de D4 con la semilla
    print("(4) Percentil 5 de D4 por semilla (20,000 trayectorias)")
    vals = []
    for rep in range(0, 6):
        W, _, _, _ = run_q9(
            seed=(9, 0, 0, rep),
            scen={"E1": E1, "D4": (0.0, 0.005, 0.02, 1.0)},
        )
        v = np.quantile(W["D4"] / W["E1"], 0.05)
        vals.append(v)
        print(
            f"  semilla (9,0,0,{rep}): {v:.4f}"
            + ("  <- semilla del libro" if rep == 0 else "")
        )
    print(f"  rango {min(vals):.4f} a {max(vals):.4f}")
    print("(5) Percentil 5 de D4 por nº de trayectorias (semilla libro)")
    for n in (2000, 5000, 10000, 20000):
        W, _, _, _ = run_q9(
            npaths=n, scen={"E1": E1, "D4": (0.0, 0.005, 0.02, 1.0)}
        )
        print(
            f"  {n:>6} tray.: {np.quantile(W['D4'] / W['E1'], 0.05):.4f}"
        )


if __name__ == "__main__":
    main()
