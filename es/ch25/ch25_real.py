"""Capítulo 25, con los datos reales.

Llama a vh8.port, vh8.PATHS, vh8.scenarios y core8.sb_index del motor
original (engine8), solo lectura. Vuelve a calcular las cinco
trayectorias de pesos con la semilla del libro (43, 0, 0, 0) y 20,000
vidas, y las compara con el X_vh.json guardado. Para ahorrar memoria,
calcula 2,500 vidas a la vez (son independientes, el resultado es el
mismo). No se escribe nada en la carpeta original.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch25_real.py
"""

import contextlib
import io
import json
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
TAUS = {"t0": 0.0, "t22": 0.22}
NAMES = {
    "fixed0": "nada",
    "fixed5": "5% fijo",
    "glide5": "5%→0",
    "fixed10": "10% fijo",
    "glide10": "10%→0",
}


def one_path(R4, IDX, w):
    """Una trayectoria: riqueza, peor caída previa, quedarse sin."""
    Ws, dds, ruins = [], [], {tn: [] for tn in TAUS}
    for a in range(0, N, CH):
        Z = R4[IDX[a : a + CH]]
        r = H.port(Z, w)  # vh8.py:45-54 tal cual
        W = np.zeros(Z.shape[0])
        for k in range(360):  # vh8.py:89-91 ahorro
            W = (W + 1.0 / 12.0) * (1 + r[:, k])
        idxr = np.cumprod(
            1 + r[:, 300:360], 1
        )  # vh8.py:92 últimos 5 años
        dd = (idxr / np.maximum.accumulate(idxr, 1) - 1).min(1)
        for tn, tau in TAUS.items():  # vh8.py:94-101 retiro 4%
            wd = 0.04 / 12.0 * W / (1.0 - tau)
            Wf = W.copy()
            ruin = np.zeros(Z.shape[0], bool)
            for k in range(360, 720):
                Wf = (Wf - wd) * (1 + r[:, k])
                ruin |= Wf <= 0
                Wf = np.where(ruin, 0.0, Wf)
            ruins[tn].append(ruin)
        Ws.append(W)
        dds.append(dd)
    W = np.concatenate(Ws)
    dd = np.concatenate(dds)
    cell = {
        "w360_p10": float(np.quantile(W, 0.10)),
        "w360_med": float(np.median(W)),
        "dd_mean": float(dd.mean()),
        "dd_gt30": float((dd < -0.30).mean()),
    }
    for tn in TAUS:
        cell["ruin_" + tn] = float(np.concatenate(ruins[tn]).mean())
    return cell, W


def main():
    t0 = time.time()
    n, scen = H.scenarios()  # 142 meses, real
    hist = scen["history"]
    print(
        f"muestra de {n} meses, media real mensual: bitcoin"
        f" {hist[:, 3].mean():.4%}, acciones {hist[:, 0].mean():.4%}"
    )
    IDX = C.sb_index(
        720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n
    )  # mismas vidas
    t = np.arange(720)
    g = np.asarray(H.PATHS["glide10"](t), float)
    print(
        "peso glide10: m0 %.3f | m239 %.3f | m300 %.3f"
        " | m359 %.5f | m360 %.3f"
        % (g[0], g[239], g[300], g[359], g[360])
    )
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vh.json")
    with open(path, encoding="utf-8") as f:
        saved = json.load(f)["paths"]
    worst = 0.0
    keep = {}
    for sname, R4 in scen.items():
        print(
            f"\n[{sname}] tray.     sin t0 sin t22"
            f"    p10    med caída m. c>30%"
        )
        for pn in (
            "fixed0",
            "fixed5",
            "glide5",
            "fixed10",
            "glide10",
        ):
            cell, W = one_path(
                R4, IDX, np.asarray(H.PATHS[pn](t), float)
            )
            keep[(sname, pn)] = W
            worst = max(
                worst,
                max(
                    abs(cell[k] - saved[sname][pn][k]) for k in cell
                ),
            )
            print(
                f"  {NAMES[pn]:<9} {cell['ruin_t0']:>8.2%} {cell['ruin_t22']:>7.2%}"
                f" {cell['w360_p10']:>7.1f} {cell['w360_med']:>6.1f}"
                f" {cell['dd_mean']:>7.1%} {cell['dd_gt30']:>7.1%}"
            )
    print(f"\nmayor brecha con el X_vh.json guardado: {worst:.2e}")
    # el retiro escala con W: quedarse sin no depende de W
    a, b = keep[("history", "glide10")], keep[("history", "fixed0")]
    print(
        f"history: glide10 más rica que fixed0 en"
        f" {np.mean(a > b):.1%} de vidas, razón mediana"
        f" {np.median(a / b):.2f}x"
    )
    print(
        "vh8.check() (JSON guardados entre sí, solo lectura):",
        end=" ",
    )
    out = io.StringIO()  # el motor imprime en otro idioma
    with contextlib.redirect_stdout(out):
        H.check()
    print("diferencias", out.getvalue().split()[-1])
    print(f"tiempo {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
