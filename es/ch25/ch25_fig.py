"""Figuras del capítulo 25: 25-4 las cinco trayectorias de pesos
(vh8.PATHS), 25-5 riqueza al jubilarse y caída previa por trayectoria
(X_vh.json guardado).

Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch25_fig.py
Salida: figs/ch25_1.png, figs/ch25_2.png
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
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import vh8 as H  # noqa: E402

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

t = np.arange(720)
fig, ax = plt.subplots(figsize=(6.4, 4.4))
sty = {
    "fixed0": (GRAY, "-", "sin bitcoin"),
    "fixed5": (GREEN, "-", "5% fijo"),
    "fixed10": (BLUE, "-", "10% fijo"),
    "glide5": (OCHRE, "--", "5%→0 (desde el año 20)"),
    "glide10": (RED, "--", "10%→0 (desde el año 20)"),
}
for pn, (c, ls, lab) in sty.items():
    ax.plot(
        t / 12.0,
        100 * np.asarray(H.PATHS[pn](t), float),
        color=c,
        ls=ls,
        lw=2,
        label=lab,
    )
ax.axvline(30, color="#999", lw=1)
ax.text(30.4, 10.6, "jubilación", color="#555", fontsize=10)
ax.set_title("Peso objetivo de bitcoin en sesenta años")
ax.set_xlabel("años desde que empezó el ahorro")
ax.set_ylabel("peso de bitcoin (%)")
ax.set_ylim(-0.5, 12)
ax.legend(
    fontsize=9,
    loc="upper center",
    bbox_to_anchor=(0.5, -0.2),
    ncol=3,
    frameon=False,
)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch25_1.png"), dpi=200)
plt.close(fig)

with open(
    os.path.join(ROOT_ENV, "results8", "main_x", "X_vh.json"),
    encoding="utf-8",
) as f:
    P = json.load(f)["paths"]
order = ["fixed0", "glide5", "fixed5", "glide10", "fixed10"]
labs = ["nada", "5%→0", "5% fijo", "10%→0", "10% fijo"]
fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.6))
x = np.arange(len(order))
wd = 0.38
beliefs = (
    ("history", BLUE, "conserva el extra"),
    ("equal_mean", OCHRE, "rinde como acciones"),
)
for i, (sn, c, nm) in enumerate(beliefs):
    med = [P[sn][p]["w360_med"] for p in order]
    axs[0].bar(x + (i - 0.5) * wd, med, wd, color=c, label=nm)
    axs[1].bar(
        x + (i - 0.5) * wd,
        [100 * P[sn][p]["dd_gt30"] for p in order],
        wd,
        color=c,
    )
axs[0].set_title("Riqueza mediana al jubilarse", fontsize=12)
axs[0].set_ylabel("años de aportes")
axs[1].set_title("Caída >30%, últimos 5 años", fontsize=12)
axs[1].set_ylabel("% de las vidas")
for a in axs:
    a.set_xticks(x)
    a.set_xticklabels(labs, rotation=35, fontsize=9)
    a.set_xlabel("trayectoria")
axs[0].legend(fontsize=8.5, frameon=False)
fig.suptitle(
    "Riqueza y caída final por trayectoria (20,000 vidas)",
    fontsize=13.5,
    fontweight="bold",
)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch25_2.png"), dpi=200)
plt.close(fig)
print("guardadas ch25_1.png, ch25_2.png")
