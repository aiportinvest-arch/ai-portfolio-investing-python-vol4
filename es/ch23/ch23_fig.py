"""Figura del capítulo 23: parte del riesgo del bitcoin según
ch23_real_out.txt (fondos A a E x parte fuera de la pensión),
comparada con su peso."""
import os
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402

FONT = Path(os.environ.get("FONT_DIR", ""))  # carpeta de fuentes, opcional
for w in ("400", "700"):
    if (FONT / f"font-{w}.ttf").exists():
        fm.fontManager.addfont(str(FONT / f"font-{w}.ttf"))
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10,
                     "axes.titlesize": 12, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figs"
COL = ["#9db4d9", "#4f7cc0", "#1f4e9c"]

rows = {}
for line in (HERE / "ch23_real_out.txt").read_text(encoding="utf-8").splitlines():
    m = re.match(r"([A-E])\(", line)
    if m:
        rows[m.group(1)] = [float(x) for x in re.findall(r"([\d.]+)% [+-]", line)]

fig, ax = plt.subplots(figsize=(6.4, 3.5))
funds = list(rows)
for j, (q, c) in enumerate(zip((5, 25, 50), COL)):
    xs = [i + (j - 1) * 0.26 for i in range(len(funds))]
    ys = [rows[f][j] for f in funds]
    ax.bar(xs, ys, 0.25, color=c, label=f"bitcoin {q}% del 10% de fuera ({q / 10:.1f}% del total)")
    for x, y in zip(xs, ys):
        ax.text(x, y + 0.6, f"{y:.0f}", ha="center", fontsize=7.5)
    ax.axhline(q / 10, color=c, ls=":", lw=1)
ax.set_xticks(range(len(funds)))
ax.set_xticklabels([f"Fondo {f}" for f in funds])
ax.set_ylabel("Parte del bitcoin en la varianza (%)")
ax.set_ylim(0, 40)
ax.legend(fontsize=7.6, loc="upper left", frameon=False)
ax.set_title("Figura 23-5 Poco peso, mucha parte del riesgo\n(2014-09 a 2026-06)")
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.005, "Fondos sustitutos: mezclas de acciones y bonos de EE. UU. Líneas punteadas: pesos.",
         fontsize=7.2, color="#6b7280")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "ch23_1.png")
print("guardadas, filas:", len(rows))
