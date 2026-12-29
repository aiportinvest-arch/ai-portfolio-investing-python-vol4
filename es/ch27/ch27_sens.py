"""Capítulo 27, sensibilidad: gira dos perillas de la variante G-K.
(a) piso de gasto esencial FLOOR_SHARE: ninguno, 60%, 75% (libro), 90%
(b) banda GK_BAND: 15%, 20% (libro), 25% (sin piso)
vk8.withdraw_gk original, mismas 20,000 vidas (semilla 43, 0, 0, 0),
80 al inicio, sin impuesto ni ingreso estable. La banda se cambia solo
en memoria y se restaura (el archivo no se edita).
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch27_sens.py
"""

import os
import sys
import time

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
import vk8 as K  # noqa: E402

N, CH = 20000, 2500
S = 3.20329408933592
CASES = [
    ("equal", 0.0, "sin bitcoin"),
    ("equal", 0.05, "5%, como acciones"),
    ("history", 0.05, "5%, extra pasado"),
]
VARIANTS = [
    ("sin piso", None, 0.20),
    ("piso 60%", 0.60, 0.20),
    ("piso 75% (libro)", 0.75, 0.20),
    ("piso 90%", 0.90, 0.20),
    ("banda 15%", None, 0.15),
    ("banda 25%", None, 0.25),
]


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    cpi_all = K.cpi_months()
    band0 = K.GK_BAND
    print(
        "falt. acum / vidas con falt. / sin dinero"
        " (inicio 80, sin impuesto ni ingreso)"
    )
    print(
        f"{'variante':<16}" + "".join(f"{c[2]:>20}" for c in CASES)
    )
    res = {v[0]: [] for v in VARIANTS}
    for lv, w, _ in CASES:
        acc = {v[0]: ([], [], []) for v in VARIANTS}
        for a in range(0, N, CH):
            ix = IDX[a : a + CH]
            r = H.port(LV[lv][ix], np.full(720, w))[:, 360:]
            cpi = cpi_all[ix][:, 360:]
            for name, fs, band in VARIANTS:
                K.GK_BAND = band
                fl = None if fs is None else fs * S
                sh, Wf = K.withdraw_gk(
                    np.full(len(ix), V.W0_B),
                    r,
                    cpi,
                    S,
                    0.0,
                    0.0,
                    360,
                    fl,
                )
                K.GK_BAND = band0
                acc[name][0].append(sh.sum(1).mean())
                acc[name][1].append((sh > 1e-12).any(1).mean())
                acc[name][2].append((Wf <= 1e-12).mean())
        for name in acc:
            res[name].append(tuple(np.mean(x) for x in acc[name]))
    for name, *_ in VARIANTS:
        cols = "".join(
            f"{c:>8.2f}/{p:>4.0%}/{q:>5.1%}"
            for c, p, q in res[name]
        )
        print(f"{name:<16}" + cols)
    print(f"tiempo {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
