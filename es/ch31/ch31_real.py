"""Capítulo 31, ejecución con los datos reales.

Comprobar la sección 31.1 con el único lugar donde el impuesto entra
en el motor (vi8.py:73-74).

Tradicional = saldo W ahorrado antes de impuestos, retirado con tasa
tau. Tipo Roth = 22% pagado al aportar, así que saldo 0.78 x W, tasa 0.
Las mismas 20,000 vidas (semilla 43,0,0,0, nivel E) y el mismo costo de
vida S del original. Los archivos originales solo se leen.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch31_real.py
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
          " (DIGITAL_ROOT no está definida).")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

N, CH, T_IN = 20000, 2000, 0.22
VARIANTS = [("Trad. 0% (sin imp.)", 1.0, 0.0),
            ("Tradicional 12%", 1.0, 0.12),
            ("Tradicional 22%", 1.0, 0.22),
            ("Tradicional 32%", 1.0, 0.32),
            ("Roth (x0.78, 0%)", 1 - T_IN, 0.0)]
TRAD, ROTH = VARIANTS[2][0], VARIANTS[4][0]


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vi.json")
    vi = json.loads(open(path, encoding="utf-8").read())
    S = vi["S"]
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    print(f"Costo de vida S = {S:.4f} (guardado), {S / 12:.4f} al mes"
          " después de impuestos")
    for w in (0.0, 0.05):
        acc = {v[0]: [0, 0.0] for v in VARIANTS}
        maxdiff = 0.0
        for a in range(0, N, CH):
            r = H.port(LV["equal"][IDX[a:a + CH]], np.full(720, w))
            Wc = np.zeros(r.shape[0])
            for k in range(360):
                Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
            out = {}
            for nm, scale, tau in VARIANTS:
                rr = r[:, 360:720]
                sh, _ = V.withdraw(Wc * scale, rr, "fixed", S, 0.0,
                                   tau, 360)
                out[nm] = sh
                acc[nm][0] += int((sh > 1e-12).any(1).sum())
                acc[nm][1] += float(sh.sum())
            d = float(np.abs(out[TRAD] - out[ROTH]).max())
            maxdiff = max(maxdiff, d)
        print(f"\nBitcoin {w * 100:g}%, nivel E, 20,000 vidas"
              " — esta corrida")
        print("  cuenta              con faltante  faltante medio")
        for nm, _, _ in VARIANTS:
            p, cum = acc[nm][0] / N * 100, acc[nm][1] / N
            print(f"  {nm:<20}{p:>10.1f}%{cum:>16.3f}")
        print("  Mayor brecha mensual, tradicional 22% y"
              f" Roth: {maxdiff:.2e}")
        cellA = vi["A"]["equal"]["w0" if w == 0 else "w5"]
        p0 = cellA["i0_t0"]["p_short"] * 100
        p22 = cellA["i0_t22"]["p_short"] * 100
        print("  Resultados guardados (X_vi.json, experimento A):")
        print(f"    impuesto 0% {p0:.1f}%, impuesto 22% {p22:.1f}%")
    print(f"\nFin ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
