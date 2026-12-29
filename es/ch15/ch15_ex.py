"""Capítulo 15, ejercicios. [1],[3] biblioteca estándar; [2],[4] DIGITAL_ROOT."""

import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
SB, SC, RHO = 0.0934, 0.7191, 0.3094


def pv(w, rho=RHO):
    v = (1 - w) ** 2 * SB ** 2 + w ** 2 * SC ** 2 + 2 * w * (1 - w) * rho * SB * SC
    return math.sqrt(v)


print("[Ej.1] menor peso cuyo cambio puntual llega a 0.5 pp (bisección)")
a, b = 0.0, 0.15
for _ in range(60):
    m = (a + b) / 2
    a, b = (m, b) if pv(m) - SB < 0.005 else (a, m)
print(f"  w = {b * 100:.2f}%  (cambio en ese peso {(pv(b) - SB) * 100:+.3f}pp)")

print("\n[Ej.3] parte de la varianza que aporta bitcoin con 5%")
w = 0.05
share = (w * w * SC ** 2 + w * (1 - w) * RHO * SB * SC) / pv(w) ** 2
print(f"  (w²σc² + w(1-w)ρσbσc) / σp² = {share:.3f}")

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("\nFalta DIGITAL_ROOT (book8_digital_asset); se omiten [2] y [4]."
          " Lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
import numpy as np  # noqa: E402
import v8  # noqa: E402

print("\n[Ej.2] veredictos con una vara de 1 pp al año (extremos guardados)")
for wt in v8.W8:
    fn = os.path.join(ROOT_ENV, "results8", "main_v", "V3", v8.wtag(wt) + ".json")
    with open(fn, encoding="utf-8") as f:
        r = json.load(f)
    print(f"  {v8.wtag(wt):6s} extremo inf. {r['lo'] * 100:+.3f}pp -> vara 0.5: {r['label']:+d},"
          f" vara 1.0: {'+1' if r['lo'] >= 0.01 else '+0'}")

print("\n[Ej.4] correlación bitcoin-acciones partida en 2020-03")
p = v8.panel().loc["2014-09":"2026-06", ["US_EQ", "US_BOND", "TBILL", "BTC"]].dropna()
PARTS = (("2014-09~2020-02", p.loc[:"2020-02"]), ("2020-03~2026-06", p.loc["2020-03":]),
         ("2014-09~2020-07 (motor, 1a)", p.iloc[:71]),
         ("2020-08~2026-06 (motor, 2a)", p.iloc[-71:]))
for nm, part in PARTS:
    r = np.corrcoef(part["BTC"], part["US_EQ"])[0, 1]
    print(f"  {nm:28s} {len(part):3d} meses  corr {r:+.3f}")
