"""Capítulo 36 con los datos reales: volver a calcular KE1 de la sección
36.7 (volatilidad en moneda local - en dólares).

Usa panel1 y stats del engine8/ke8.py original y rng_for, sb_index, judge
de core8, solo para lectura. ke8.main escribe archivos de resultados, así
que no se llama; se siguen el mismo orden (rng_for(21, 0, 0, 0) ->
sb_index(n, 1999, 6.0) -> judge) y la misma fórmula de caída máxima
(ke8.py:157-159). Cada celda se compara con el resultado guardado
(ke.KE1). Se imprimen el tamaño de los vaivenes de cada moneda y su
correlación con bitcoin. Necesita DIGITAL_ROOT.
"""
import json
import os
import sys
import time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
if not (DR / "engine8" / "ke8.py").is_file():
    print("Sin el motor original, lea la salida en out/.")
    sys.exit(0)
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR",
                      str(HERE.parent / "_work" / "ch36" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ke8 as K  # noqa: E402

t0 = time.time()
P = K.panel1()
X = P.to_numpy(float)
n = len(X)
print(f"panel KE1: {n} meses {P.index[0]}~{P.index[-1]},")
print(f"columnas {list(P.columns)}")
rng = C.rng_for(K.Q1, 0, 0, 0)
d, D = K.stats(1, X, C.sb_index(n, K.B_MAIN, K.L_BLOCK, rng))
j = C.judge(d, D, K.SESOI1)
saved = json.loads((DR / "writing" / "values" / "results_values_plus.json")
                   .read_text(encoding="utf-8"))["ke"]["KE1"]
print(f"valor crítico simultáneo c = {j['c']:.4f}"
      f" (guardado {saved['KRW']['c']:.4f}), vara ±{K.SESOI1 * 100:g} pts")


def mdd(r):
    v = np.cumprod(1 + r)
    return float((v / np.maximum.accumulate(v) - 1).min())


b = X[:, 0]
print("\nmon. dif.(pts)  intervalo(pts)  etiq igual dentro  caída máx. local/USD")
bad = 0
for i, cur in enumerate(K.CUR):
    sv = saved[cur]
    lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
    ml, mu = mdd((1 + b) * (1 + X[:, 1 + i]) - 1), mdd(b)
    same = abs(d[i] - sv["d"]) < 1e-12 and abs(lo - sv["lo"]) < 1e-9 and \
        j["label"][i] == sv["label"] and abs(ml - sv["max_drawdown_local"]) < 1e-12
    bad += not same
    band = "sí" if -K.SESOI1 < lo and hi < K.SESOI1 else ""
    print(f"{cur}  {d[i] * 100:+6.2f}  [{lo * 100:+5.2f}, {hi * 100:+5.2f}]  "
          f"{j['label'][i]:+d}  {'sí' if same else 'no'}  {band:3s}  "
          f"{ml * 100:5.1f} / {mu * 100:5.1f}")
print(f"celdas que difieren del valor guardado: {bad}")

print(f"\nvolatilidad anual de bitcoin en dólares"
      f" {b.std(ddof=1) * np.sqrt(12) * 100:.1f}%")
print("mon.  desv. mens.  corr. con bitcoin  volat. anual en moneda local")
for i, cur in enumerate(K.CUR):
    f = X[:, 1 + i]
    loc = (1 + b) * (1 + f) - 1
    print(f"{cur}    {f.std(ddof=1) * 100:5.2f}%        "
          f"{np.corrcoef(b, f)[0, 1]:+.2f}"
          f"                {loc.std(ddof=1) * np.sqrt(12) * 100:5.1f}%")
print(f"tiempo {time.time() - t0:.1f} s")
