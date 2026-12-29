"""Figuras del capítulo 3: (1) múltiplo de riesgo por peso con intervalos
simultáneos (dos muestras), (2) peso en dinero contra parte del riesgo.

Solo lee results_values_plus.json (DIGITAL_ROOT). FONT_DIR es opcional.
"""

import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT = os.environ.get("FONT_DIR", "")
for wt in ("400", "700"):
    f = os.path.join(FONT, f"font-{wt}.ttf")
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
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print("Se requiere DIGITAL_ROOT.")
    sys.exit(0)
with open(
    os.path.join(
        ROOT_ENV, "writing", "values", "results_values_plus.json"
    ),
    encoding="utf-8",
) as fh:
    r = json.load(fh)["r"]["Q3"]
K = ["w0p5", "w1", "w2", "w3", "w5", "w7p5", "w10", "w15"]
WV = [0.5, 1, 2, 3, 5, 7.5, 10, 15]
x = range(len(K))

fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.axhspan(1.5, 2.5, color="#e5e7eb", zorder=0)
ax.axhline(2, color=GRAY, lw=0.8)
for sn, off, col, nm in (
    ("S1_BTC", -0.12, BLUE, "desde 2014-09"),
    ("S2", 0.12, OCHRE, "desde 2018-01"),
):
    for i, k in enumerate(K):
        z = r[sn][k]
        lab = z.get("label", 0)
        ax.plot(
            [i + off] * 2,
            [z["lo"] + 2, z["hi"] + 2],
            color=col,
            lw=2.2,
            alpha=1 if lab else 0.45,
        )
        ax.plot(i + off, z["d"] + 2, "o", color=col, ms=4.5)
    ax.plot([], [], color=col, lw=2.2, marker="o", label=nm)
ax.set_xticks(list(x))
ax.set_xticklabels([f"{v:g}%" for v in WV])
ax.set_xlabel("peso de bitcoin")
ax.set_ylabel("múltiplo de riesgo (riesgo ÷ peso)")
ax.text(5.5, 1.6, "línea 2, vara ±0.5", fontsize=9, color=GRAY)
ax.legend(fontsize=9, loc="upper left", frameon=False)
ax.set_title(
    "Múltiplo de riesgo, intervalo de 95% (tenue: sin veredicto)",
    fontsize=12,
)
fig.savefig(os.path.join(OUT, "ch03_1.png"), bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 3.6))
share = [w * (r["S1_BTC"][k]["d"] + 2) for w, k in zip(WV, K)]
lo = [w * (r["S1_BTC"][k]["lo"] + 2) for w, k in zip(WV, K)]
hi = [w * (r["S1_BTC"][k]["hi"] + 2) for w, k in zip(WV, K)]
ax.fill_between(
    WV,
    lo,
    hi,
    color=BLUE,
    alpha=0.15,
    label="rango del intervalo",
)
ax.plot(
    WV, share, "o-", color=BLUE, label="parte del riesgo (de la varianza)"
)
ax.plot(WV, WV, "--", color=GRAY, label="peso en dinero")
ax.plot(
    WV,
    [2 * w for w in WV],
    ":",
    color=RED,
    label="peso en dinero x 2",
)
for w, s in zip(WV, share):
    if w in (5, 10, 15):
        ax.annotate(
            f"{s:.0f}%",
            (w, s),
            textcoords="offset points",
            xytext=(-6, 7),
            fontsize=9,
        )
ax.set_xlabel("peso de bitcoin (%)")
ax.set_ylabel("parte de la varianza del portafolio (%)")
ax.legend(fontsize=8.5, loc="upper left", frameon=False)
ax.set_title(
    "5% del dinero, cerca de 20% de la varianza (2014-09~2026-06)",
    fontsize=11.5,
)
fig.savefig(os.path.join(OUT, "ch03_2.png"), bbox_inches="tight")
plt.close(fig)
print("Guardado: ch03_1.png, ch03_2.png")
