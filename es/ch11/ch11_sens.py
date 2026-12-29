"""Capítulo 11, sensibilidad: plazo, momento de la tasa de depósito,
tasa de los hogares (BADLAR menos x) y primer mes de inicio. No escribe
en la carpeta de origen. Las ventanas vienen de ch11_real.windows
(= latam8.py:158-166).
"""

import os
import sys

sys.dont_write_bytecode = True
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
import latam8 as LA  # noqa: E402
from ch11_real import windows  # noqa: E402


def row(label, w):
    dep = np.array([x[1] for x in w])
    stb = np.array([x[2] for x in w])
    cash = np.array([x[3] for x in w])
    print(
        f"  {label}  (n {len(w):>3})\n"
        f"    med.dep {np.median(dep) * 100:6.1f}%  estab>dep"
        f" {np.mean(stb > dep) * 100:5.1f}%  efec>dep"
        f" {np.mean(cash > dep) * 100:5.1f}%  dep<0"
        f" {np.mean(dep < 0) * 100:5.1f}%"
    )


def main():
    df = LA.panel11()
    print("(1) Plazo (pérdida 0, costo 0.5%)")
    for h in (6, 12, 24, 36, 48):
        row(f"{h} meses", windows(df, h, 0.0, 0.005))
    print(
        "(2) Cuándo se aplica la tasa (12 meses, pérdida 0, costo 0.5%)"
    )
    row(
        "libro: tasa de fin de mes, mes siguiente",
        windows(df, 12, 0.0, 0.005, lag=0),
    )
    row("cambio: el mismo mes", windows(df, 12, 0.0, 0.005, lag=1))
    print(
        "(3) Tasa de hogares = BADLAR − x pp (12 m, pérd. 0, costo 0.5%)"
    )
    for hc in (0.0, 2.0, 5.0, 10.0):
        row(
            f"BADLAR − {hc:g}%p",
            windows(df, 12, 0.0, 0.005, haircut=hc),
        )
    print(
        "(4) Con el primer mes de inicio, fin de 2016-12 (12 meses)"
    )
    row("desde fin de 2017-01 (libro)", windows(df, 12, 0.0, 0.005))
    row(
        "desde fin de 2016-12",
        windows(df, 12, 0.0, 0.005, skip0=False),
    )
    print(
        "(5) Pérdida de paridad x costo (12 meses): proporción estab>dep"
    )
    print("       costo  0%    0.5%    1%     3%     5%")
    for L in (0.0, 0.02, 0.05, 0.10, 0.20):
        vals = []
        for c in (0.0, 0.005, 0.01, 0.03, 0.05):
            w = windows(df, 12, L, c)
            vals.append(np.mean([x[2] > x[1] for x in w]) * 100)
        print(
            f"  pérd. {L * 100:3.0f}% "
            + " ".join(f"{v:6.1f}" for v in vals)
        )


if __name__ == "__main__":
    main()
