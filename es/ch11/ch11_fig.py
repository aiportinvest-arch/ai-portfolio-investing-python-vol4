"""Figuras del capítulo 11: (1) proporción de ventanas en que la
stablecoin superó al depósito, ocho celdas (resultados guardados), (2)
rendimiento real a un año por mes de inicio (depósito y efectivo en
dólares, datos reales)."""

import json
import os
import sys

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "Sin el motor original, lea la salida guardada. (Defina"
        " DIGITAL_ROOT: la carpeta book8_digital_asset.)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import latam8 as LA  # noqa: E402
from ch11_real import windows  # noqa: E402

plt.rcParams.update(
    {
        "font.family": ["Segoe UI", "DejaVu Sans"],
        "font.size": 11,
        "axes.titlesize": 13.5,
        "axes.titleweight": "bold",
        "axes.unicode_minus": False,
        "figure.dpi": 200,
    }
)
BLUE, GRAY, RED, GREEN, OCHRE = (
    "#1f4e9c",
    "#6b7280",
    "#c0392b",
    "#2e8b57",
    "#b8860b",
)
OUT = os.path.join(os.path.dirname(HERE), "figs")

base = os.path.join(ROOT_ENV, "results8", "main", "Q11", "none")
labs, stb, cash = [], [], []
for h in LA.Q11_H:
    for L in LA.Q11_LOSS:
        for c in LA.Q11_COST:
            name = "h%d_loss%d_cost%g" % (h, int(L * 100), c * 100)
            j = json.load(
                open(
                    os.path.join(base, name + ".json"),
                    encoding="utf-8",
                )
            )
            labs.append(
                "%dm\npérd %d%%\ncosto %g%%" % (h, L * 100, c * 100)
            )
            stb.append(j["share_stable_beats_deposit"] * 100)
            cash.append(j["share_cash_beats_deposit"] * 100)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
x = np.arange(len(labs))
ax.bar(x, stb, 0.6, color=[BLUE] * 4 + [GREEN] * 4)
ax.plot(
    x,
    cash,
    "_",
    color=RED,
    ms=22,
    mew=2.2,
    label="el efectivo en dólares superó al depósito",
)
for xi, v in zip(x, stb):
    ax.text(xi, v - 2, "%.0f" % v, ha="center", va="top",
            fontsize=9, color="white")
ax.axhline(50, color=GRAY, lw=0.8, ls=":")
ax.set_xticks(x)
ax.set_xticklabels(labs, fontsize=7.8)
ax.set_ylim(0, 80)
ax.set_ylabel("Ventanas ganadas (%)")
ax.set_title(
    "Meses en que la stablecoin superó al depósito"
)
ax.legend(frameon=False, fontsize=9, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch11_1.png"))
plt.close(fig)

df = LA.panel11()
w = windows(df, 12, 0.0, 0.005)
t = [p.to_timestamp() for p, _, _, _ in w]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(
    t,
    [x[1] * 100 for x in w],
    color=OCHRE,
    label="depósito en pesos (BADLAR)",
)
ax.plot(
    t,
    [x[3] * 100 for x in w],
    color=BLUE,
    label="dólares en efectivo (tipo oficial)",
)
ax.axhline(0, color=GRAY, lw=0.8)
ax.set_title("Rendimiento real a un año por mes de inicio")
ax.set_xlabel("Inicio de la tenencia (fin de mes)")
ax.set_ylabel("Rendimiento real (%)")
ax.legend(frameon=False, fontsize=9.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch11_2.png"))
plt.close(fig)
print("ok")
