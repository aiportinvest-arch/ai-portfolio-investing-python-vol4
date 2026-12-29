"""Figuras del capítulo 10: (1) las 15 estimaciones con intervalos
simultáneos (results8/main/Q10 guardado), (2) crecimiento que quita el
impuesto (trayectoria real)."""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"),
)
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "Sin el motor original, lea la salida guardada. (Defina"
        " DIGITAL_ROOT: la carpeta book8_digital_asset.)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
HERE = os.path.dirname(os.path.abspath(__file__))

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import run8 as R  # noqa: E402
import tax8 as T  # noqa: E402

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
RL = {
    "M": "Mensual",
    "Q": "Trimestr.",
    "A": "Anual",
    "BAND50": "Banda±50%",
    "BH": "Sin reb.",
}
CL = {"T0": GREEN, "T1": OCHRE, "T2": RED}
TL = {"T0": "sin imp.", "T1": "15%/24%", "T2": "23.8%/40.8%"}

base = os.path.join(ROOT_ENV, "results8", "main", "Q10", "S1_BTC")
fig, axs = plt.subplots(
    1, 2, figsize=(6.4, 3.9), gridspec_kw={"width_ratios": [4, 1.3]}
)
for ax, rules in (
    (axs[0], ["M", "Q", "A", "BAND50"]),
    (axs[1], ["BH"]),
):
    for ri, r in enumerate(rules):
        for ti, rg in enumerate(("T0", "T1", "T2")):
            j = json.load(
                open(
                    os.path.join(base, f"{rg}_{r}.json"),
                    encoding="utf-8",
                )
            )
            d, lo, hi = (
                j["d"] * 100,
                (j["d"] - j["c"] * j["s"]) * 100,
                (j["d"] + j["c"] * j["s"]) * 100,
            )
            x = ri + (ti - 1) * 0.22
            ax.errorbar(
                x,
                d,
                yerr=[[d - lo], [hi - d]],
                fmt="o",
                color=CL[rg],
                ms=4,
                capsize=2,
                label=(
                    TL[rg] if (ri == 0 and ax is axs[0]) else None
                ),
            )
    ax.axhspan(-0.25, 0.25, color=GRAY, alpha=0.25, lw=0)
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.set_xticks(range(len(rules)))
    ax.set_xticklabels([RL[r] for r in rules])
axs[0].set_ylabel("Brecha anual tras impuestos (pp)")
axs[0].set_xlabel("Regla de rebalanceo")
axs[1].set_xlabel("Regla")
axs[0].legend(frameon=False, fontsize=9, loc="upper left")
fig.suptitle(
    "60/40 con 5% bitcoin − 60/40, tras impuestos (15 celdas)",
    fontsize=13.5,
    fontweight="bold",
)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch10_1.png"))
plt.close(fig)

X, cal, _ = R.sample("S1_BTC")
S, names, pairs = T.q10_specs()
a = np.empty((1, len(S)))
T.tax_batch(X, np.arange(len(X))[None, :], cal, S, a)
idx = {k: n for n, k in enumerate(names)}
rules = T.TAX_RULES
d60 = [
    (
        a[0, pairs[idx["T0_" + r]][1]]
        - a[0, pairs[idx["T2_" + r]][1]]
    )
    * 100
    for r in rules
]
dbt = [
    (
        a[0, pairs[idx["T0_" + r]][0]]
        - a[0, pairs[idx["T2_" + r]][0]]
    )
    * 100
    for r in rules
]
fig, ax = plt.subplots(figsize=(6.4, 3.5))
x = np.arange(len(rules))
ax.bar(x - 0.18, d60, 0.36, color=GRAY, label="60/40")
ax.bar(x + 0.18, dbt, 0.36, color=BLUE, label="60/40 + 5% bitcoin")
ax.set_xticks(x)
ax.set_xticklabels([RL[r] for r in rules])
ax.set_ylabel("Recorte del crecimiento anual (pp)")
ax.set_xlabel("Regla de rebalanceo")
ax.set_title("Tasas máximas (T2) frente a sin impuesto (T0)")
ax.legend(frameon=False, fontsize=9.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch10_2.png"))
plt.close(fig)
print("ok")
