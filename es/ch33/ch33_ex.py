"""Capítulo 33, respuestas de los ejercicios. Solo lee los resultados
guardados (DIGITAL_ROOT)."""
import json
import os
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
VAL = DR / "writing" / "values" / "results_values_plus.json"
if not VAL.is_file():
    print("Sin el motor original, lea la salida en out/.")
    sys.exit(0)
d = json.loads(VAL.read_text(encoding="utf-8"))

# Ejercicio 1: juzgar a mano la celda de 5% del capítulo 3
r = d["r"]["Q3"]["S1_BTC"]["w5"]
lo = r["d"] - r["c"] * r["s"]
print(f"[1] Q3 w5: d={r['d']:.4f}, c={r['c']:.4f}, s={r['s']:.4f}"
      f"\n    -> lo = d - c*s = {lo:.4f}, vara {r['sesoi']}")
print(f"    lo >= vara ? {lo >= r['sesoi']} (etiqueta guardada {r['label']});"
      f"\n    el veredicto desaparece sobre el múltiplo {lo / r['sesoi']:.3f}")
for w in ("w0p5", "w1", "w2", "w3", "w5", "w7p5", "w10", "w15"):
    x = d["r"]["Q3"]["S1_BTC"][w]
    s2 = d["r"]["Q3"]["S2"][w]["label"]
    print(f"    {w:5s} múlt. {x['rm']:.2f} [{x['rm_lo']:.2f}, {x['rm_hi']:.2f}]"
          f"  lo-2={x['lo']:+.3f}  etiq. {x['label']}  etiq. S2 {s2}")

# Ejercicio 2: celdas azules si la etiqueta de S2 reemplaza la de defecto
blue_s2 = blue_v = 0
for g in ("Q2a", "Q2b", "Q3", "Q4"):
    smp = d["r"][g]
    for k, x in smp[list(smp.keys())[0]].items():
        blue_v += bool(x.get("final_label", x["label"]))
        if k in smp.get("S2", {}):
            blue_s2 += bool(smp["S2"][k]["label"])
print(f"[2] celdas azules en grupos de dos muestras (Q2a, Q2b, Q3, Q4):"
      f"\n    por defecto {blue_v}, con S2 {blue_s2}")

# Ejercicio 3: proporción de veredictos con las 12 celdas KE
print(f"[3] 32/270 = {32 / 270 * 100:.2f}%, 32/282 = {32 / 282 * 100:.2f}%")

# Ejercicio 4: margen (lo - vara) de las celdas con veredicto de V6
m = sorted(x["lo"] - x["sesoi"] for x in d["c"]["V6"].values() if x["label"])
print(f"[4] márgenes de los 23 veredictos de V6: mínimo {m[0]:.5f},"
      f" mediana {m[len(m) // 2]:.5f},")
print(f"    máximo {m[-1]:.5f} (vara 0.0025)")
print(f"    celdas con margen menor que 10% de la vara (0.00025):"
      f" {sum(1 for x in m if x < 0.00025)}")
