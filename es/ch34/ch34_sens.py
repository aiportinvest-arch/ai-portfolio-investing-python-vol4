"""Capítulo 34, sensibilidad: cómo cambia la proporción de vidas con
faltante cuando el ingreso estable cubre de 0% a 90% del costo de vida.

El libro calculó solo 0%, 50% y 80%. La misma función original
(vi8.withdraw) llena los pasos de 10 puntos. Impuesto de 22% sobre los
retiros, retiro fijo. Para ahorrar tiempo se usan solo las primeras
10,000 de las 20,000 vidas (misma semilla, primera mitad en el mismo
orden), así que los puntos de 50% y 80% difieren un poco de los de
20,000 vidas. Imprime una tabla y guarda las cifras de la figura en
_work/ch34/sens.json (no se escribe nada en la carpeta original).
"""
import json
import os
import sys
import time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
if not (DR / "engine8" / "vi8.py").is_file():
    print("Sin el motor original, lea la salida en out/.")
    sys.exit(0)
WORK = Path(__file__).resolve().parent.parent / "_work" / "ch34"
os.environ.setdefault("NUMBA_CACHE_DIR", str(WORK / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

t0 = time.time()
VI = DR / "results8" / "main_x" / "X_vi.json"
S = json.loads(VI.read_text(encoding="utf-8"))["S"]
n, LV, e_hist = V.level_returns()
IDX = C.sb_index(720, V.N, 6.0, C.rng_for(43, 0, 0, 0), total=n)[:10000]
SH = [round(0.1 * i, 1) for i in range(10)]
tau = 0.22
res = {}
for lv in ("below", "equal", "history"):
    for w in (0.0, 0.05):
        Z = LV[lv][IDX]
        r = H.port(Z, np.full(720, w))
        Wc = np.zeros(len(Z))
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        for e in ("A", "B"):
            row = []
            for I in SH:
                W0 = Wc.copy() if e == "A" else np.full(len(Z), V.W0_B)
                sh, Wf = V.withdraw(W0, r[:, 360:], "fixed", S, I * S, tau, 360)
                st = V.shortfall_stats(sh, None)
                row.append({"I": I, "p_short": st["p_short"],
                            "cum_short": st["cum_short"],
                            "ruin": float((Wf <= 1e-12).mean())})
            res[e + "_" + lv + "_" + V.wtag(w)] = row
        del Z, r

print("10,000 vidas, impuesto 22%, retiro fijo.")
print("celda = vidas con faltante (%), entre paréntesis = faltante medio")
print("acumulado de 30 años (múltiplo del costo de vida anual S)")
for part in (SH[:5], SH[5:]):
    print("\ningreso      " + " ".join(f"{int(I * 100):>11d}%" for I in part))
    for key, row in res.items():
        cells = [x for x in row if x["I"] in part]
        print(f"{key:12s} " + " ".join(
            f"{x['p_short'] * 100:6.2f}({x['cum_short'] / S:4.2f})" for x in cells))
print(f"\ntiempo {time.time() - t0:.0f} s")
WORK.mkdir(parents=True, exist_ok=True)
(WORK / "sens.json").write_text(json.dumps({"S": S, "res": res}), encoding="utf-8")
