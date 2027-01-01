"""Capítulo 34 con los datos reales: volver a calcular las celdas de la
tabla de la sección 34.5 con las funciones originales y compararlas con
los resultados guardados.

Experimentos A y B del capítulo 26 (ingreso estable 0% y 50%) y el
refuerzo del capítulo 27 (80%). Solo se usan funciones puras de engine8
(vi8.level_returns, vi8.withdraw, vh8.port, core8.rng_for,
core8.sb_index); no se llama a vi8.run ni a vk8.run (escriben archivos
de resultados). Las 20,000 vidas se calculan de 5,000 en 5,000. Las
vidas son independientes, así que partirlas da los mismos valores. El
costo de vida S es el valor guardado en X_vi.json y se recalcula como 4%
de la mediana del patrimonio sin bitcoin al jubilarse.
La carpeta original es la variable de entorno DIGITAL_ROOT. Ahí no se
escribe nada.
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
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR",
                      str(HERE.parent / "_work" / "ch34" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

t0 = time.time()
MX = DR / "results8" / "main_x"
vi = json.loads((MX / "X_vi.json").read_text(encoding="utf-8"))
vk = json.loads((MX / "X_vk.json").read_text(encoding="utf-8"))
S = vi["S"]
n, LV, e_hist = V.level_returns()
rng = C.rng_for(43, 0, 0, 0)
IDX = C.sb_index(720, V.N, 6.0, rng, total=n)
print(f"panel mensual de {n} meses, {V.N} vidas x 720 meses,")
print(f"costo de vida S = {S:.4f} (guardado),"
      f" rendimiento extra mensual histórico {e_hist:.4f}")

CH = 5000
INC = {"i0": 0.0, "i50": 0.5, "i80": 0.8}
TAU = {"t0": 0.0, "t22": 0.22}
cnt = {}          # (exp, nivel, peso, ingreso, imp.) -> vidas con faltante
w360_equal0 = []
for lv in ("below", "equal", "history"):
    for w in (0.0, 0.05):
        for a in range(0, V.N, CH):
            Z = LV[lv][IDX[a:a + CH]]
            r = H.port(Z, np.full(720, w))
            Wc = np.zeros(len(Z))
            for k in range(360):
                Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
            if lv == "equal" and w == 0.0:
                w360_equal0.append(Wc.copy())
            for inm, I in INC.items():
                for tn, tau in TAU.items():
                    shA, _ = V.withdraw(Wc.copy(), r[:, 360:], "fixed",
                                        S, I * S, tau, 360)
                    shB, _ = V.withdraw(np.full(len(Z), V.W0_B), r[:, 360:], "fixed",
                                        S, I * S, tau, 360)
                    for e, sh in (("A", shA), ("B", shB)):
                        key = (e, lv, V.wtag(w), inm, tn)
                        cnt[key] = cnt.get(key, 0) + int((sh > 1e-12).any(1).sum())
S_re = V.S_RULE * float(np.median(np.concatenate(w360_equal0)))
print(f"S recalculado: {S_re:.6f}  guardado {S:.6f}"
      f"  diferencia {abs(S_re - S):.2e}")


def saved(e, lv, w, inm, tn):
    if inm == "i80":
        return vk["i80"][e][lv][w][tn]["p_short"]
    if e == "A":
        return vi["A"][lv][w][inm + "_" + tn]["p_short"]
    return vi["B"][lv][w]["fixed_" + inm + "_" + tn]["p_short"]


print("\nVidas con faltante (de 20,000: número, parte)  recalculado/guardado")
bad = 0
for e in ("A", "B"):
    for inm in INC:
        for tn in TAU:
            line = []
            for lv in ("below", "equal", "history"):
                for w in ("w0", "w5"):
                    m = cnt[(e, lv, w, inm, tn)]
                    head = f"{lv[0]}{w[1:]} {m:5d} vidas {m / V.N * 100:6.3f}%"
                    if inm == "i80" and lv == "below":
                        line.append(head + "   (no guardado)")
                        continue
                    sv = saved(e, lv, w, inm, tn)
                    ok = abs(m / V.N - sv) < 1e-12
                    bad += not ok
                    line.append(head + f" / {sv * 100:6.3f}%" + ("" if ok else " !"))
            print(f"exp. {e} ingreso {inm:3s} impuesto {tn:3s}")
            for x in line:
                print("   " + x)
print(f"\nceldas que difieren del valor guardado: {bad}")
print("(b=por debajo, e=igual que acciones, h=historia; 0/5=% bitcoin)")
print(f"tiempo {time.time() - t0:.0f} s")
