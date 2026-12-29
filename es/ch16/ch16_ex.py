"""Capítulo 16, ejercicios. [1],[2] biblioteca estándar (valores de
ch16_real); [3],[4] leen DIGITAL_ROOT."""

import os
import random
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")

VOL = [0.154, 0.150, 0.246, 0.307, 0.249, 0.190, 0.242, 0.205, 0.156, 0.163, 0.135]
RAW = [-1.64, -1.68, -0.50, 0.53, -1.90, -1.81, -7.47, -5.20, -7.64, -3.59]


def ranks(a):
    o = sorted(range(len(a)), key=lambda i: a[i])
    r = [0] * len(a)
    for k, i in enumerate(o):
        r[i] = k + 1
    return r


def sp_next(a):
    x, y = ranks(a[:-1]), ranks(a[1:])
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((p - mx) * (q - my) for p, q in zip(x, y))
    return sxy / (sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y)) ** 0.5


print("[Ej.1] ¿cada cuánto sale la persistencia 0.43 al revolver?")
obs = sp_next(VOL)
rng = random.Random(161)
hit = 0
for _ in range(20000):
    v = VOL[:]
    rng.shuffle(v)
    hit += sp_next(v) >= obs - 1e-12
print(f"  observado {obs:.3f}, parte de 20,000 revolturas igual o mayor {hit / 20000:.3f}")

print("\n[Ej.2] pesos elegidos con piso de -5% (se permite pedir prestado)")
pick = [min(max(r, -5.0), 15.0) for r in RAW]
print("  " + ", ".join(f"{p:+.2f}%" for p in pick))
print(f"  negativo en {sum(p < 0 for p in pick)} años, en -5% en {sum(p == -5.0 for p in pick)}")

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("\nFalta DIGITAL_ROOT (book8_digital_asset); se omiten [3] y [4]."
          " Lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import v8  # noqa: E402

cols = ["US_EQ", "US_BOND", "TBILL", "BTC"]
p = v8.panel().loc["2014-09":"2026-06", cols].dropna()

print("\n[Ej.3] persistencia de rangos con años calendario (ene-dic)")
yrs = [y for y in range(2015, 2026)]
vol = [p.loc[str(y), "BTC"].std(ddof=1) for y in yrs]
ret = [np.prod(1 + p.loc[str(y), "BTC"]) - 1 for y in yrs]


def sp(a):
    return float(pd.Series(a[:-1]).corr(pd.Series(a[1:]), method="spearman"))


print(f"  {yrs[0]}~{yrs[-1]} ({len(yrs)} años, pares {len(yrs) - 1}): volatilidad {sp(vol):+.3f},"
      f" rend. {sp(ret):+.3f}")

print("\n[Ej.4] ventanas de las decisiones 2020-01 y 2025-01")
for a, b in (("2017-01", "2019-12"), ("2022-01", "2024-12")):
    w = p.loc[a:b]
    base = 0.6 * w["US_EQ"] + 0.4 * w["US_BOND"]
    sc, sb = w["BTC"].std(ddof=1) * 12 ** 0.5, base.std(ddof=1) * 12 ** 0.5
    rho = np.corrcoef(base, w["BTC"])[0, 1]
    print(f"  {a}~{b}: corr {rho:+.3f}, razón de vol. {sc / sb:.1f}x,"
          f" umbral sb/sc {sb / sc:.3f}, mín. var. {v8.mv_weight(w.to_numpy(float)) * 100:+.2f}%")
