"""Figuras del capítulo 26: 26-4 proporción con faltante por nivel y peso
en tres paneles (ingreso estable e impuesto), 26-5 proporción con
faltante según la duración de la jubilación. Dibuja el X_vi.json
guardado.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch26_fig.py
"""

import json
import os
import sys

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print("Falta DIGITAL_ROOT (carpeta book8_digital_asset).")
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams.update(
    {
        "font.family": ["Segoe UI", "DejaVu Sans"],
        "font.size": 11,
        "axes.titlesize": 13.5,
        "axes.titleweight": "bold",
        "axes.unicode_minus": False,
    }
)
BLUE, GRAY, RED, GREEN, OCHRE = (
    "#1f4e9c",
    "#6b7280",
    "#c0392b",
    "#2e8b57",
    "#b8860b",
)
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "figs"
)
with open(
    os.path.join(ROOT_ENV, "results8", "main_x", "X_vi.json"),
    encoding="utf-8",
) as f:
    D = json.load(f)

LVS = ["below", "equal", "half", "history"]
LVN = ["menor", "igual", "mitad", "historia"]
WS = ["w0", "w2", "w5", "w10", "w15"]
WN = ["0%", "2%", "5%", "10%", "15%"]
PANELS = [
    ("i0_t0", "sin ingreso, sin imp."),
    ("i0_t22", "sin ingreso, imp. 22%"),
    ("i50_t22", "ingreso 50%, imp. 22%"),
]
fig, axs = plt.subplots(1, 3, figsize=(6.4, 3.4), sharey=True)
for ax, (key, title) in zip(axs, PANELS):
    M = np.array(
        [
            [100 * D["A"][lv][w][key]["p_short"] for lv in LVS]
            for w in WS
        ]
    )
    ax.imshow(M, cmap="Blues", vmin=0, vmax=90, aspect="auto")
    for i in range(len(WS)):
        for j in range(len(LVS)):
            ax.text(
                j,
                i,
                f"{M[i, j]:.1f}",
                ha="center",
                va="center",
                fontsize=7.5,
                color="white" if M[i, j] > 50 else "black",
            )
    ax.set_xticks(range(4))
    ax.set_xticklabels(LVN, fontsize=8, rotation=30)
    ax.set_title(title, fontsize=9.5)
    ax.set_xlabel("rendimiento esperado", fontsize=9)
axs[0].set_yticks(range(5))
axs[0].set_yticklabels(WN, fontsize=9)
axs[0].set_ylabel("peso de bitcoin")
fig.suptitle(
    "Vidas con algún faltante (%)",
    fontsize=13.5,
    fontweight="bold",
)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch26_1.png"), dpi=200)
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 3.6))
yrs = [30, 35, 40]
for lv, w, c, ls, nm in (
    ("equal", "w0", GRAY, "-", "sin bitcoin"),
    ("equal", "w5", OCHRE, "-", "5%, rinde como acciones"),
    ("history", "w5", BLUE, "--", "5%, conserva el extra"),
):
    v = [100 * D["len"][lv][w]["y%d" % y]["p_short"] for y in yrs]
    ax.plot(yrs, v, color=c, ls=ls, marker="o", lw=2, label=nm)
    for x, y in zip(yrs, v):
        ax.text(
            x, y + 0.6, f"{y:.1f}", ha="center", fontsize=9, color=c
        )
ax.set_xticks(yrs)
ax.set_xlabel("duración de la jubilación (años)")
ax.set_ylabel("vidas con faltante (%)")
ax.set_title("Faltante según la duración de la jubilación")
ax.set_ylim(-1, 21)
ax.legend(fontsize=9, frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch26_2.png"), dpi=200)
plt.close(fig)
print("guardadas ch26_1.png, ch26_2.png")
