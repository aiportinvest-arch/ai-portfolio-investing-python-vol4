"""Capítulo 35 con los datos reales: volver a calcular KE2 de la sección
35.6 (múltiplo de riesgo en KRW - múltiplo en USD).

Usa panel2, rm_diff y _rm del engine8/ke8.py original y rng_for,
sb_index, judge de core8, solo para lectura. ke8.main escribe archivos
de resultados, así que no se llama; se sigue el mismo orden
(rng_for(22, 0, 0, 0) -> sb_index(n, 1999, 6.0) -> judge). Cada celda se
compara con el resultado guardado (ke.KE2 de
writing/values/results_values_plus.json). Se imprimen los múltiplos en
USD y KRW y la correlación del cambio del tipo con los activos.
La carpeta original es DIGITAL_ROOT. Ahí no se escribe nada.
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
                      str(HERE.parent / "_work" / "ch35" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ke8 as K  # noqa: E402

t0 = time.time()
P = K.panel2()
X = P.to_numpy(float)
n = len(X)
print(f"panel KE2: {n} meses {P.index[0]}~{P.index[-1]},")
print(f"columnas {list(P.columns)}")
rng = C.rng_for(K.Q2, 0, 0, 0)
IDX = C.sb_index(n, K.B_MAIN, K.L_BLOCK, rng)
d, D = K.stats(2, X, IDX)
j = C.judge(d, D, K.SESOI2)
saved = json.loads((DR / "writing" / "values" / "results_values_plus.json")
                   .read_text(encoding="utf-8"))["ke"]["KE2"]
print(f"valor crítico simultáneo c = {j['c']:.4f}"
      f" (guardado {saved['w5']['c']:.4f}), vara ±{K.SESOI2}")
print("\npeso    dif. d  intervalo (d -/+ c*s)  etiq. d guard. igual dentro")
bad = 0
for i, w in enumerate(K.W8):
    tag = K.wtag(w).replace(".", "p")
    sv = saved[tag]
    lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
    same = abs(d[i] - sv["d"]) < 1e-12 and abs(lo - sv["lo"]) < 1e-9 and \
        j["label"][i] == sv["label"]
    bad += not same
    band = "sí" if -K.SESOI2 < lo and hi < K.SESOI2 else ""
    print(f"{w * 100:5.1f}%  {d[i]:+.3f}  [{lo:+.3f}, {hi:+.3f}]  {j['label'][i]:+d}"
          f"    {sv['d']:+.3f}    {'sí' if same else 'no'}   {band}")
print(f"celdas que difieren del valor guardado: {bad}")

# ---- múltiplo de riesgo en KRW y USD
e, b, c, f = X[:, 0], X[:, 1], X[:, 2], X[:, 3]
k = lambda r: (1 + r) * (1 + f) - 1  # noqa: E731
usd, krw = K._rm(e, b, c), K._rm(k(e), k(b), k(c))
print("\npeso    múltiplo USD  múltiplo KRW")
for w, u, a in zip(K.W8, usd, krw):
    print(f"{w * 100:5.1f}%   {u:7.2f}      {a:7.2f}")

# ---- cambio del tipo (f > 0: el won se debilita) frente a los activos
cor = np.corrcoef(np.vstack([f, e, b, c]))[0]
print(f"\ncambio mensual KRW/USD: media {f.mean() * 100:+.2f}%,"
      f" desv. est. {f.std(ddof=1) * 100:.2f}%")
print(f"correlación: acciones EE. UU. {cor[1]:+.2f}, bonos {cor[2]:+.2f},"
      f" bitcoin {cor[3]:+.2f}")
worst = np.argsort(e)[:12]
print(f"cambio medio KRW/USD en los 12 peores meses de las acciones"
      f" {f[worst].mean() * 100:+.2f}%\n    (rendimiento medio de acciones"
      f" {e[worst].mean() * 100:+.1f}%)")

# ---- peso 5%: cómo cambian la covarianza y la varianza en wones
w = 0.05
Pu = (1 - w) * (0.6 * e + 0.4 * b) + w * c
Pk = (1 - w) * (0.6 * k(e) + 0.4 * k(b)) + w * k(c)
cu, vu = np.cov(c, Pu)[0, 1], Pu.var(ddof=1)
ck, vk = np.cov(k(c), Pk)[0, 1], Pk.var(ddof=1)
print("\ndescomposición con peso 5% (mensual, x1e4)")
print(f"  USD: cov(BTC, P) {cu * 1e4:7.2f}  var(P) {vu * 1e4:6.2f}"
      f"  múltiplo {cu / vu:.2f}")
print(f"  KRW: cov(BTC, P) {ck * 1e4:7.2f}  var(P) {vk * 1e4:6.2f}"
      f"  múltiplo {ck / vk:.2f}")
print(f"tiempo {time.time() - t0:.1f} s")
