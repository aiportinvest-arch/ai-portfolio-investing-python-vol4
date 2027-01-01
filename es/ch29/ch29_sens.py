"""Capítulo 29, sensibilidad: cambia el tamaño, la duración, el momento y
el peso del choque.

Estos cálculos no están en el libro original.

(A) Pesos 0, 2, 5, 10, 15% x seis choques en el primer año de
    jubilación (mes 366): tamaños -50, -70, -90%, tres meses seguidos
    a -70% y con acciones.
(B) Mueve el mes del choque de 300 (cinco años antes de jubilarse) a
    660 (año 25 de la jubilación).
Nivel E, impuesto 0%, sin ingreso estable, las mismas 20,000 vidas del
original (semilla 43,0,0,0).
Las funciones originales solo se leen; el resumen se escribe solo en la
carpeta de trabajo (_work/ch29).
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch29_sens.py
"""
import json
import os
import sys
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("Sin el motor original, lea la salida guardada"
          " (falta DIGITAL_ROOT).")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

N, CH = 20000, 2000
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "_work", "ch29")


def p_short(LVlv, IDX, w, S, shocks):
    """Proporción de vidas con faltante (imp. 0). Como vj8.cell_A."""
    cnt = 0
    for a in range(0, N, CH):
        Z = LVlv[IDX[a:a + CH]].copy()
        for m, col, val in shocks:
            Z[:, m, col] = val
        r = H.port(Z, np.full(720, w))
        Wc = np.zeros(Z.shape[0])
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        sh, _ = V.withdraw(Wc, r[:, 360:720], "fixed", S, 0.0, 0.0, 360)
        cnt += int((sh > 1e-12).any(1).sum())
    return cnt / N


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vj.json")
    S = json.loads(open(path, encoding="utf-8").read())["S"]
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    E = LV["equal"]
    scen = [("Sin choque", []), ("BTC -50%", [(366, 3, -0.5)]),
            ("BTC -70%", [(366, 3, -0.7)]),
            ("BTC -90%", [(366, 3, -0.9)]),
            ("BTC -70% 3 meses",
             [(m, 3, -0.7) for m in (366, 367, 368)]),
            ("BTC -70%+acc. -20%", [(366, 3, -0.7), (366, 0, -0.2)])]
    ws = [0.0, 0.02, 0.05, 0.10, 0.15]
    A = {}
    print("(A) Choque en el 1er año de jubilación (mes 366):"
          " vidas\n    con faltante, E, imp. 0%")
    print(f"{'choque':<22}" + "".join(f"{w * 100:>7g}%" for w in ws))
    for nm, sh in scen:
        A[nm] = [p_short(E, IDX, w, S, sh) for w in ws]
        print(f"{nm:<22}" + "".join(f"{x * 100:>7.1f}%" for x in A[nm]))
    print("Aumento sobre sin choque (puntos):")
    for nm, _ in scen[1:]:
        d = [(x - y) * 100 for x, y in zip(A[nm], A["Sin choque"])]
        print(f"{nm:<22}" + "".join(f"{x:>+7.1f} " for x in d))
    print(f"[{time.time() - t0:.0f} s]")
    months = [300, 330, 359, 366, 390, 420, 480, 540, 600, 660]
    B = {"btc_w5": [], "joint_w0": [], "joint_w5": []}
    print("\n(B) Mover el mes del choque: vidas con faltante, E,"
          " imp. 0%")
    print("mes    vs jubil.  BTC 5%  conj. 0%  conj. 5%")
    for m in months:
        jt = [(m, 3, -0.7), (m, 0, -0.2)]
        b5 = p_short(E, IDX, 0.05, S, [(m, 3, -0.7)])
        j0 = p_short(E, IDX, 0.0, S, jt)
        j5 = p_short(E, IDX, 0.05, S, jt)
        B["btc_w5"].append(b5)
        B["joint_w0"].append(j0)
        B["joint_w5"].append(j5)
        print(f"{m:>5}{(m - 360) / 12:>+8.1f} a{b5 * 100:>8.1f}%"
              f"{j0 * 100:>9.1f}%{j5 * 100:>9.1f}%")
    os.makedirs(WORK, exist_ok=True)
    out = {"weights": ws, "A": A, "months": months, "B": B}
    path = os.path.join(WORK, "sens.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"Fin ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
