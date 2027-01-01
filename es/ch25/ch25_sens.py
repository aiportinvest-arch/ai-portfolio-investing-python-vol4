"""Capítulo 25, sensibilidad: trayectorias descendentes que el libro
original no probó, con vh8.port original.

Bajada de 5, 10 o 15 años, y conservar 2% tras la jubilación. Misma
semilla (43, 0, 0, 0), 20,000 vidas, sin impuesto a los retiros. La
fila de bajada de 10 años a 0 debe igualar la glide10 del libro. Las
demás son variantes nuevas fijadas por esta edición.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch25_sens.py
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

N, CH = 20000, 2500


def glide(w0, years, floor):
    """Bajada recta de w0 al piso antes del mes 360."""
    s = 360 - 12 * years

    def f(t):
        down = floor + (w0 - floor) * (360 - t) / (12.0 * years)
        return np.where(t < s, w0, np.where(t < 360, down, floor))

    return f


VARIANTS = [
    ("10% fijo (ref)", lambda t: 0.10 + 0.0 * t),
    ("10%→0, 5 años", glide(0.10, 5, 0.0)),
    ("10%→0, 10 años (libro)", glide(0.10, 10, 0.0)),
    ("10%→0, 15 años", glide(0.10, 15, 0.0)),
    ("10%→2%, 10 años", glide(0.10, 10, 0.02)),
]


def run(R4, IDX, w):
    Ws, ru, dds = [], [], []
    for a in range(0, N, CH):
        r = H.port(R4[IDX[a : a + CH]], w)
        W = np.zeros(r.shape[0])
        for k in range(360):
            W = (W + 1.0 / 12.0) * (1 + r[:, k])
        idxr = np.cumprod(1 + r[:, 300:360], 1)
        dds.append(
            (idxr / np.maximum.accumulate(idxr, 1) - 1).min(1)
        )
        wd = 0.04 / 12.0 * W
        Wf = W.copy()
        ruin = np.zeros(r.shape[0], bool)
        for k in range(360, 720):
            Wf = (Wf - wd) * (1 + r[:, k])
            ruin |= Wf <= 0
            Wf = np.where(ruin, 0.0, Wf)
        Ws.append(W)
        ru.append(ruin)
    W, ru, dd = (
        np.concatenate(Ws),
        np.concatenate(ru),
        np.concatenate(dds),
    )
    return (
        np.median(W),
        np.quantile(W, 0.1),
        ru.mean(),
        (dd < -0.30).mean(),
    )


def main():
    t0 = time.time()
    n, scen = H.scenarios()
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    t = np.arange(720)
    print("sin impuesto, retiro fijo de 4% de la riqueza, 20,000 vidas")
    for sn, R4 in scen.items():
        print(
            f"\n[{sn}] tray.              riq. med    p10   sin din."
            f"  c.>30%"
        )
        for nm, f in VARIANTS:
            med, p10, ruin, dd30 = run(
                R4, IDX, np.asarray(f(t), float)
            )
            print(
                f"  {nm:<21} {med:>8.1f} {p10:>8.1f} {ruin:>8.2%} {dd30:>9.1%}"
            )
    print(f"\ntiempo {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
