"""Figuras del capítulo 4: (1) diferencia de Sharpe por regla, con el intervalo
de 5% y las estimaciones con otros pesos,
(2) la trayectoria del peso de bitcoin por regla con datos reales (meta 5%,
antes de operar).

(1) lee results_values_plus.json, (2) usa la función run8.sample del motor.
Entorno: DIGITAL_ROOT, FONT_DIR (opcional).
"""

import json
import os
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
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
sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba_cache"),
)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
import run8 as R  # noqa: E402

with open(
    os.path.join(
        ROOT_ENV, "writing", "values", "results_values_plus.json"
    ),
    encoding="utf-8",
) as fh:
    r = json.load(fh)["r"]["Q4"]["S1_BTC"]
RULES = ["M", "A", "BAND25", "BAND50", "CAP150", "VOLT", "BH"]
LAB = [
    "mensual",
    "anual",
    "banda ±25%",
    "banda ±50%",
    "recorte a 1.5x",
    "límite de volatilidad",
    "comprar y mantener",
]
W = ["w1", "w2", "w3", "w5", "w7p5", "w10"]

fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.axvspan(-0.05, 0.05, color="#e5e7eb", zorder=0)
ax.axvline(0, color=GRAY, lw=0.8)
for i, rl in enumerate(RULES):
    y = len(RULES) - 1 - i
    z = r[f"{rl}_w5"]
    col = RED if z["hi"] < 0 else BLUE
    ax.plot(
        [max(z["lo"], -0.6), z["hi"]], [y, y], color=col, lw=2.4
    )
    ax.plot(z["d"], y, "o", color=col, ms=5)
    for w in W:
        ax.plot(
            r[f"{rl}_{w}"]["d"], y + 0.22, "|", color=GRAY, ms=7
        )
ax.set_yticks(range(len(RULES)))
ax.set_yticklabels(LAB[::-1])
ax.set_xlim(-0.6, 0.35)
ax.set_xlabel("diferencia de Sharpe anual vs. trimestral")
ax.text(
    -0.58,
    -0.75,
    "comprar y mantener empieza en −1.04 (cortado)",
    fontsize=8.5,
    color=GRAY,
)
ax.text(0.06, 6.35, "vara ±0.05", fontsize=8.5, color=GRAY)
ax.set_ylim(-1.0, 6.7)
ax.set_title(
    "Intervalo con 5% (barra), seis pesos (marcas)", fontsize=12.5
)
fig.savefig(os.path.join(OUT, "ch04_1.png"), bbox_inches="tight")
plt.close(fig)

X, cal, idx = R.sample("S1_BTC")


def weights(rule, prm, wc=0.05, cc=0.002, tc=0.0002):
    te, tb = 0.6 * (1 - wc), 0.4 * (1 - wc)
    h = np.array([te, tb, wc]) * (1 - ((te + tb) * tc + wc * cc))
    pre = []
    for t in range(len(X)):
        h = h * (1 + X[t, [0, 1, 3]])
        V = h.sum()
        cw = h[2] / V
        m = cal[t]
        pre.append(cw)
        full = {"Q": m % 3 == 2, "A": m == 11, "BH": False}.get(
            rule
        )
        if rule == "BAND50":
            full = cw < 0.5 * wc or cw > 1.5 * wc
        if rule == "CAP150":
            full = m == 11
            if not full and cw > 1.5 * wc:
                ex = h[2] - wc * V
                a0 = h[0] / (h[0] + h[1])
                h = h + np.array([ex * a0, ex * (1 - a0), -ex])
        if full:
            h = np.array([te, tb, wc]) * V
    return np.array(pre)


fig, ax = plt.subplots(figsize=(6.4, 3.6))
for rl, nm, col, ls in (
    ("Q", "trimestral", BLUE, "-"),
    ("A", "anual", OCHRE, "-"),
    ("BAND50", "banda ±50%", GREEN, "-"),
    ("CAP150", "recorte a 1.5x", RED, "--"),
    ("BH", "comprar y mantener", GRAY, ":"),
):
    ax.plot(
        idx, weights(rl, 0) * 100, ls, color=col, lw=1.3, label=nm
    )
ax.axhline(5, color="black", lw=0.6)
ax.axhline(10, color="black", lw=0.6, ls=":")
ax.set_ylim(0, 45)
ax.set_ylabel("peso de bitcoin antes de operar (%)")
ax.set_xlabel("mes (2014-09~2026-06)")
ax.text(idx[2], 10.8, "2x la meta", fontsize=8.5)
ax.legend(fontsize=8.5, ncol=2, loc="center right", frameon=False)
ax.set_title(
    "Peso por regla, meta 5% (comprar y mantener cortado)",
    fontsize=12.5,
)
fig.savefig(os.path.join(OUT, "ch04_2.png"), bbox_inches="tight")
plt.close(fig)
print("Guardado: ch04_1.png, ch04_2.png")
