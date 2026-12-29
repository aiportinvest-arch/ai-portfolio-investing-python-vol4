"""Figuras del capítulo 27: 27-6 faltante acumulado promedio por regla de
retiro, 27-7 trayectoria de ejemplo (vida del percentil 10, bitcoin
gana como las acciones, 5%). Dibuja los X_vi, X_vj, X_vk, X_vl.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch27_fig.py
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


def load(name):
    with open(
        os.path.join(ROOT_ENV, "results8", "main_x", name),
        encoding="utf-8",
    ) as f:
        return json.load(f)


VI, VJ, VK, VL = (
    load("X_vi.json"),
    load("X_vj.json"),
    load("X_vk.json"),
    load("X_vl.json"),
)
S = VI["S"]


def cum(lv, wt, rule):
    if rule in ("fixed", "rate", "finite"):
        return VI["B"][lv][wt][f"{rule}_i0_t0"]["cum_short"]
    if rule == "gr":
        return VJ["gr"][lv][wt]["i0_t0"]["cum_short"]
    return VK["gk"][lv][wt][f"{rule}_i0_t0"]["cum_short"]


RULES = [
    ("fixed", "fija"),
    ("rate", "tasa 4%"),
    ("finite", "años\nrestantes"),
    ("gr", "límites\nsimples"),
    ("gk", "variante\nG-K"),
    ("gk_floor", "G-K +\npiso 75%"),
]
CASES = [
    ("equal", "w0", "sin bitcoin", GRAY),
    ("equal", "w5", "5%, como acciones", OCHRE),
    ("history", "w5", "5%, extra pasado", BLUE),
]
fig, ax = plt.subplots(figsize=(6.4, 4.0))
x = np.arange(len(RULES))
for j, (lv, wt, nm, c) in enumerate(CASES):
    v = [cum(lv, wt, r) for r, _ in RULES]
    ax.bar(x + (j - 1) * 0.27, v, 0.27, color=c, label=nm)
    for xi, vi in zip(x, v):
        ax.text(
            xi + (j - 1) * 0.27,
            vi + 0.08,
            f"{vi:.1f}",
            ha="center",
            fontsize=7.5,
            color=c,
        )
ax.set_xticks(x)
ax.set_xticklabels([n for _, n in RULES], fontsize=9)
ax.set_ylabel("años de aportes")
ax.set_xlabel(
    "regla de retiro (inicio 80, sin impuesto ni ingreso)"
)
ax.set_ylim(0, 6.6)
ax.set_title("Faltante acumulado promedio por regla")
ax.legend(fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch27_1.png"), dpi=200)
plt.close(fig)

P = VL["paths"]["p10"]["equal_w5"]
STY = [
    ("fixed", "fija", GRAY, "-"),
    ("rate", "tasa 4%", GREEN, "-"),
    ("finite", "años restantes", RED, "--"),
    ("gk", "variante G-K", BLUE, "-"),
]
fig, axs = plt.subplots(2, 1, figsize=(6.4, 5.6), sharex=True)
yrs = np.arange(1, 361) / 12
for rule, nm, c, ls in STY:
    axs[0].plot(
        yrs, P[rule]["balance"], color=c, ls=ls, lw=1.6, label=nm
    )
    axs[1].plot(
        yrs,
        np.array(P[rule]["spend_annual"]) / S,
        color=c,
        ls=ls,
        lw=1.6,
        label=nm,
    )
axs[0].set_ylabel("saldo de la cuenta")
axs[0].set_title("Una vida de ejemplo: saldo y gasto real")
axs[1].axhline(1.0, color="black", lw=0.8)
axs[1].set_ylabel("gasto ÷ costo de vida S")
axs[1].set_xlabel("años desde la jubilación")
axs[0].legend(fontsize=8.5, frameon=False, ncol=4, loc="lower left")
axs[0].set_ylim(-5, 160)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch27_2.png"), dpi=200)
plt.close(fig)
print("guardadas ch27_1.png, ch27_2.png")
