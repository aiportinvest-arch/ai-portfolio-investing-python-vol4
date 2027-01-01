"""Capítulo 26, sensibilidad: cambia la meta de costo de vida S a 3.5%, 4%
y 4.5% de la riqueza mediana y agrega una celda con 25% de ingreso
estable. vi8.withdraw y vh8.port originales, misma semilla
(43, 0, 0, 0), 20,000 vidas, sin impuesto. La columna 4% con ingreso 0
debe igualar al libro; las demás son variantes de esta edición.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch26_sens.py
"""

import os
import sys
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print("Falta DIGITAL_ROOT (carpeta book8_digital_asset).")
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

N, CH = 20000, 2500
CASES = [
    ("S=3.5%", 0.035, 0.0),
    ("S=4%(libro)", 0.04, 0.0),
    ("S=4.5%", 0.045, 0.0),
    ("4%,ing.25%", 0.04, 0.25),
]


def accumulate(r):
    W = np.zeros(r.shape[0])
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[:, k])
    return W


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    W0 = [
        accumulate(
            H.port(LV["equal"][IDX[a : a + CH]], np.zeros(720))
        )
        for a in range(0, N, CH)
    ]
    med = float(np.median(np.concatenate(W0)))
    print(
        f"mediana sin bitcoin {med:.2f}: S con"
        f" 3.5% {0.035 * med:.2f}, 4% {0.04 * med:.2f},"
        f" 4.5% {0.045 * med:.2f}"
    )
    print("proporción de vidas con algún faltante (sin impuesto)")
    print("nivel    peso" + "".join(f"{c[0]:>14}" for c in CASES))
    for lv in ("below", "equal", "half", "history"):
        for w in (0.0, 0.05):
            acc = {c[0]: [] for c in CASES}
            for a in range(0, N, CH):
                r = H.port(LV[lv][IDX[a : a + CH]], np.full(720, w))
                W = accumulate(r)
                for nm, rate, inc in CASES:
                    S = rate * med
                    sh, _ = V.withdraw(
                        W.copy(),
                        r[:, 360:],
                        "fixed",
                        S,
                        inc * S,
                        0.0,
                        360,
                    )
                    acc[nm].append((sh > 1e-12).any(1).mean())
            cols = "".join(
                f"{np.mean(acc[c[0]]):>14.1%}" for c in CASES
            )
            print(f"{lv:<8} {w:>4.0%} " + cols)
    print(f"tiempo {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
