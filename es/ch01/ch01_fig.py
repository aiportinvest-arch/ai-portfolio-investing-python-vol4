"""Figuras del capítulo 1: (1) los pasos de una pregunta y su código,
(2) la mayor tasa de falsos veredictos en la prueba de nulidad.

La figura 2 lee resultados guardados (null en results_values_plus.json):
DIGITAL_ROOT.
"""

import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

FONT = os.environ.get("FONT_DIR", "")  # carpeta de fuentes, opcional
for w in ("400", "700"):
    f = os.path.join(FONT, f"font-{w}.ttf")
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
plt.rcParams.update(
    {
        "font.family": ["Segoe UI", "DejaVu Sans"],
        "font.size": 11,
        "axes.titlesize": 13.5,
        "axes.titleweight": "bold",
        "axes.unicode_minus": False,
        "savefig.dpi": 200,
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

# ---------------------------------------------------------------- figura 1-1
steps = [
    (
        "Registrar",
        "preguntas,\nvaras,\nmuestras",
        "prereg/*.json",
    ),
    (
        "Sellar",
        "SHA-256 del\nJSON ordenado,\n16 dígitos",
        "a7792827d4924c9b",
    ),
    (
        "Nulidad",
        "tasa de falsos\nveredictos\nsin efecto",
        "run8.py null",
    ),
    (
        "Cálculo",
        "1,999 remues-\ntreos, un JSON\npor celda",
        "run8.py main",
    ),
    (
        "Veredicto,\ncontrol",
        "|d| − c·s ≥\nvara;\n223 celdas",
        "core8.judge\nrun8.aggregate",
    ),
]
fig, ax = plt.subplots(figsize=(6.4, 3.0))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4)
ax.axis("off")
for i, (h, d, c) in enumerate(steps):
    x = 0.1 + i * 2.0
    ax.add_patch(
        FancyBboxPatch(
            (x, 1.25),
            1.7,
            2.1,
            boxstyle="round,pad=0.03,rounding_size=0.12",
            fc="#eef2fa",
            ec=BLUE,
            lw=1.2,
        )
    )
    ax.text(
        x + 0.85,
        3.0,
        h,
        ha="center",
        va="center",
        fontsize=10.5,
        weight="bold",
        color=BLUE,
    )
    ax.text(
        x + 0.85, 2.15, d, ha="center", va="center", fontsize=7.6
    )
    ax.text(
        x + 0.85,
        0.85,
        c,
        ha="center",
        va="center",
        fontsize=6.8,
        color=GRAY,
        family="monospace",
    )
    if i < 4:
        ax.annotate(
            "",
            xy=(x + 2.0, 2.3),
            xytext=(x + 1.72, 2.3),
            arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.2),
        )
ax.text(
    5,
    0.25,
    "Los precios se descargaron después del sello. La corrección A0 también fue anterior.",
    ha="center",
    fontsize=8,
    color=GRAY,
)
ax.set_title("Cinco pasos de una pregunta y su código")
fig.savefig(os.path.join(OUT, "ch01_1.png"), bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- figura 1-2
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print("Sin DIGITAL_ROOT: se omite la figura 1-2")
    sys.exit(0)
V = json.load(
    open(
        os.path.join(
            ROOT_ENV,
            "writing",
            "values",
            "results_values_plus.json",
        ),
        encoding="utf-8",
    )
)
order = [
    "Q2a",
    "Q2b",
    "Q3",
    "Q4",
    "Q5a",
    "Q6a",
    "Q6b",
    "Q10",
    "Q13",
]
rates = [V["null"][q]["max_rate"] for q in order]
lo = [V["null"][q]["max_lo"] for q in order]
hi = [V["null"][q]["max_hi"] for q in order]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
x = range(len(order))
ax.bar(
    x,
    [r * 100 for r in rates],
    color=BLUE,
    width=0.6,
    label="mayor tasa de falsos veredictos",
)
ax.errorbar(
    x,
    [r * 100 for r in rates],
    yerr=[
        [max(0.0, 100 * (r - l)) for r, l in zip(rates, lo)],
        [max(0.0, 100 * (h - r)) for r, h in zip(rates, hi)],
    ],
    fmt="none",
    ecolor=GRAY,
    capsize=3,
    lw=1,
)
ax.axhline(5, color=RED, ls="--", lw=1.2)
ax.text(
    len(order) - 0.6,
    5.2,
    "meta 5%",
    color=RED,
    fontsize=9,
    ha="right",
)
ax.axhline(33 / 500 * 100, color=OCHRE, ls=":", lw=1.2)
ax.text(
    len(order) - 0.6,
    33 / 500 * 100 + 0.2,
    "límite para pasar 33/500 = 6.6%",
    color=OCHRE,
    fontsize=9,
    ha="right",
)
for i, r in enumerate(rates):
    ax.text(
        i + 0.36,
        r * 100 + 0.08,
        f"{r * 100:.1f}",
        ha="center",
        fontsize=8.5,
    )
ax.set_xticks(list(x))
ax.set_xticklabels(order)
ax.set_ylabel(
    "historias sintéticas con falso veredicto (%)", fontsize=9.5
)
ax.set_xlabel("grupo de preguntas")
ax.set_ylim(0, 8)
ax.set_title("Prueba de nulidad: falsos veredictos sin efecto")
fig.savefig(os.path.join(OUT, "ch01_2.png"), bbox_inches="tight")
plt.close(fig)
print("Guardado: ch01_1.png, ch01_2.png")
