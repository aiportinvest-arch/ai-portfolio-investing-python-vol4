"""Capítulo 28, sensibilidad: (a) divida la muestra en tres partes (47,
47, 48 meses), use una sola y vea cómo se separa la respuesta; (b) con
el mismo generador (bloque medio 6, muestra completa), cambie solo la
semilla y vea cuánto se mueve el resultado.
vh8.port y vi8.withdraw originales, 20,000 vidas, sin impuesto, costo
de vida S como en el libro. Las semillas rng_for(43, 20+j, 0, 0) y
rng_for(43, 30+j, 0, 0) son nuevas de esta edición.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch28_sens.py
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

N, CH = 20000, 2500
S = 3.20329408933592


def cell(Z, w):
    shorts, Ws = [], []
    for a in range(0, N, CH):
        r = H.port(Z[a : a + CH], np.full(720, w))
        Wc = np.zeros(r.shape[0])
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        sh, _ = V.withdraw(
            Wc.copy(), r[:, 360:], "fixed", S, 0.0, 0.0, 360
        )
        shorts.append((sh > 1e-12).any(1).mean())
        Ws.append(Wc)
    return float(np.mean(shorts)), float(
        np.median(np.concatenate(Ws))
    )


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    cuts = [0, 47, 94, n]
    print(
        "(a) tres partes, bloque medio 6: vidas con faltante /"
        " riqueza mediana sin bitcoin"
    )
    print(
        "parte (meses) media acc.  equal w0     equal w5"
        "      hist w5   riqueza"
    )
    for j in range(3):
        a, b = cuts[j], cuts[j + 1]
        IDX = (
            C.sb_index(
                720,
                N,
                6.0,
                C.rng_for(43, 20 + j, 0, 0),
                total=b - a,
            )
            + a
        )
        p0, med = cell(LV["equal"][IDX], 0.0)
        p5, _ = cell(LV["equal"][IDX], 0.05)
        ph, _ = cell(LV["history"][IDX], 0.05)
        eq = LV["history"][a:b, 0].mean()
        print(
            f"{a:>3}-{b - 1:<3}      {eq:>+8.3%} {p0:>9.2%} {p5:>12.2%}"
            f" {ph:>12.2%} {med:>9.1f}"
        )
    print(
        "\n(b) bloque 6, muestra completa, otra semilla: equal w0"
    )
    vals = []
    for j in range(5):
        IDX = C.sb_index(
            720, N, 6.0, C.rng_for(43, 30 + j, 0, 0), total=n
        )
        p0, _ = cell(LV["equal"][IDX], 0.0)
        vals.append(p0)
        print(f"  semilla (43,  {30 + j}, 0, 0): {p0:.2%}")
    print(
        f"  rango en cinco semillas {min(vals):.2%} a {max(vals):.2%}"
    )
    print(f"tiempo {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
