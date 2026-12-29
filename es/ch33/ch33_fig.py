"""Figuras del capítulo 33: (1) celdas y veredictos por capítulo, (2)
veredictos según el múltiplo de la vara. Solo lee los resultados
guardados (DIGITAL_ROOT)."""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not Path(ROOT_ENV).is_dir():
    print("Defina DIGITAL_ROOT con la carpeta book8_digital_asset.")
    sys.exit(0)
DR = Path(ROOT_ENV)
sys.path.insert(0, str(DR.parent / "book8_web"))
import build_digitallab_data as BD  # noqa: E402

plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = Path(__file__).resolve().parent.parent / "figs"
OUT.mkdir(exist_ok=True)

d = json.loads((DR / "writing" / "values" / "results_values_plus.json")
               .read_text(encoding="utf-8"))
rows = []
for g, ch, row, cols in BD.GROUPS:
    if g.startswith("Q"):
        smp = d["r"][g]
        first = smp[list(smp.keys())[0]]
        for k, r in first.items():
            rows.append((g, ch, r["lo"], r["hi"], r["sesoi"],
                         first[k].get("final_label", r.get("label", 0))))
    else:
        src = d["v"][g] if g in ("V1", "V2", "V3", "V4", "V5") else d["c"][g]
        for k, r in src.items():
            rows.append((g, ch, r["lo"], r["hi"], r["sesoi"], r.get("label", 0)))

# (1) por capítulo
cells, ver = defaultdict(int), defaultdict(int)
for g, ch, lo, hi, se, lab in rows:
    cells[ch] += 1
    ver[ch] += bool(lab)
chs = sorted(cells)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
x = range(len(chs))
ax.bar(x, [cells[c] for c in chs], color="#d1d5db", label="Celdas comparadas")
ax.bar(x, [ver[c] for c in chs], color=BLUE, label="Veredictos")
for i, c in enumerate(chs):
    ax.text(i, cells[c] + 2, f"{ver[c]}/{cells[c]}", ha="center", fontsize=8.5,
            color=GRAY)
ax.set_xticks(list(x))
ax.set_xticklabels([f"C{c}" for c in chs], fontsize=9)
ax.set_ylabel("Celdas")
ax.set_xlabel("Capítulo del libro (Parte 1: 2–13, refuerzos: 15–19)")
ax.set_title("270 celdas por capítulo y los 32 veredictos")
ax.legend(frameon=False, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "ch33_1.png")
plt.close(fig)

# (2) múltiplo de la vara
K = [0, 0.25, 0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0, 2.5, 3.0]
tot = [sum(1 for r in rows if r[2] >= k * r[4] or r[3] <= -k * r[4]) for k in K]
v6 = [sum(1 for r in rows if r[0] == "V6" and (r[2] >= k * r[4] or r[3] <= -k * r[4]))
      for k in K]
ins = [sum(1 for r in rows if r[2] > -k * r[4] and r[3] < k * r[4]) for k in K]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(K, tot, "-o", color=BLUE, label="Celdas con veredicto (todas)")
ax.plot(K, v6, "-s", color=OCHRE, label="de ellas, V6 del capítulo 17")
ax.plot(K, ins, "-^", color=GREEN, label="Intervalo entero dentro de ± vara")
ax.axvline(1.0, color=GRAY, ls="--", lw=1)
ax.text(1.03, max(tot) * 0.92, "Vara registrada (k=1)", color=GRAY, fontsize=9)
ax.set_xlabel("Múltiplo k aplicado a la vara")
ax.set_ylabel("Celdas")
ax.set_title("Cómo se mueve el número de veredictos con la vara")
ax.legend(frameon=False, fontsize=9, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "ch33_2.png")
plt.close(fig)
print("guardadas ch33_1.png ch33_2.png", tot[K.index(1.0)], v6[K.index(1.0)])
