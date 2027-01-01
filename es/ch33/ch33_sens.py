"""Capítulo 33, sensibilidad: cuántas de las 270 celdas dan veredicto si
cambia la vara.

La regla core8.judge da veredicto cuando |d| - c*s >= vara. Los
resultados guardados tienen lo = d - c*s, hi = d + c*s y la vara, así
que los veredictos se pueden recontar con la vara multiplicada por k (c
es un cuantil max-T y no depende de la vara). Solo k = 1 es el veredicto
registrado; lo demás es un "qué pasaría si". Necesita DIGITAL_ROOT.
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
WEB = DR.parent / "book8_web"
if not ((DR / "writing" / "values").is_dir()
        and (WEB / "build_digitallab_data.py").is_file()):
    print("Sin el motor original, lea la salida en out/.")
    sys.exit(0)
sys.path.insert(0, str(WEB))
import build_digitallab_data as BD  # noqa: E402

VAL = DR / "writing" / "values" / "results_values_plus.json"
d = json.loads(VAL.read_text(encoding="utf-8"))
rows = []   # (grupo, capítulo, lo, hi, vara), 1.ª muestra (pantalla por defecto)
for g, ch, row, cols in BD.GROUPS:
    if g.startswith("Q"):
        smp = d["r"][g]
        src = smp[list(smp.keys())[0]]
    else:
        src = d["v"][g] if g in ("V1", "V2", "V3", "V4", "V5") else d["c"][g]
    for k, r in src.items():
        rows.append((g, ch, r["lo"], r["hi"], r["sesoi"]))


def count(k):
    by = defaultdict(int)
    for g, ch, lo, hi, se in rows:
        if lo >= k * se or hi <= -k * se:
            by[ch] += 1
    return by


def inside(k):
    return sum(1 for g, ch, lo, hi, se in rows if lo > -k * se and hi < k * se)


K = [0.0, 0.25, 0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0, 3.0]
chs = sorted({r[1] for r in rows})
print(f"{len(rows)} celdas. Veredictos por múltiplo k de la vara (por cap.) y")
print("celdas cuyo intervalo queda dentro de +/- k x vara")
print("   k  total | " + " ".join(f"{c:>3d}" for c in chs) + " | dentro")
for k in K:
    by = count(k)
    line = " ".join(f"{by.get(c, 0):3d}" for c in chs)
    print(f"{k:5.2f} {sum(by.values()):5d} | {line} | {inside(k):4d}")

v6 = d["c"]["V6"]
print("\nCapítulo 17 V6: celdas con veredicto por aversión al riesgo")
print("(pesos 1, 2, 3, 5, 7.5, 10, 15%)")
for g in sorted({k.split("_")[0] for k in v6}, key=BD.gkey):
    ks = sorted([k for k in v6 if k.startswith(g + "_")], key=BD.wkey)
    print(f"  {g:6s} " + "".join("■" if v6[k]["label"] else "·" for k in ks))
print("■ = veredicto, · = no demostrado")
