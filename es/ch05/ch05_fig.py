"""Figuras del capítulo 5 con datos reales (data8) y las funciones originales.
Requiere DIGITAL_ROOT; solo escribe en figs/."""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"),
)
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "Falta DIGITAL_ROOT (carpeta book8_digital_asset). Sin el motor, lea la salida en out/."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
FIGS = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "figs",
)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import questions8 as Q  # noqa: E402

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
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

p = R.panel()
X, cal, dt = R.sample("S1_BTC", p)
st = X[:, 5] > 0.5

# Figura 5-1: caída del índice desde su máximo de 1934 y meses de estrés
idx = (1 + p["US_EQ"]).cumprod()
dd = (idx / idx.cummax() - 1).loc[dt]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.fill_between(
    dt, dd.values * 100, 0, color=BLUE, alpha=0.25, step="mid"
)
ax.plot(
    dt,
    dd.values * 100,
    color=BLUE,
    lw=1.2,
    drawstyle="steps-mid",
    label="Índice de acciones vs. su máximo (desde 1934)",
)
for i in np.flatnonzero(st):
    ax.axvspan(
        dt[i] - pd.Timedelta(days=14),
        dt[i] + pd.Timedelta(days=14),
        color=RED,
        alpha=0.25,
        lw=0,
    )
ax.axhline(
    -10, color=RED, lw=1, ls="--", label="Umbral de estrés -10%"
)
ax.set_title(
    "Estrés: 16 meses en 3 episodios (2014-09 a 2026-06)"
)
ax.set_xlabel("Mes")
ax.set_ylabel("Desde el máximo (%)")
ax.legend(loc="lower left", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch05_1.png"))
plt.close(fig)

# Figura 5-11: rendimientos mensuales de bitcoin contra acciones
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.scatter(
    X[~st, 0] * 100,
    X[~st, 3] * 100,
    s=14,
    color=GRAY,
    alpha=0.7,
    label=f"Demás meses: {int((~st).sum())} (corr. {np.corrcoef(X[~st, 0], X[~st, 3])[0, 1]:+.2f})",
)
ax.scatter(
    X[st, 0] * 100,
    X[st, 3] * 100,
    s=26,
    color=RED,
    label=f"Meses de estrés: {int(st.sum())} (corr. {np.corrcoef(X[st, 0], X[st, 3])[0, 1]:+.2f})",
)
ax.axhline(0, color="#999", lw=0.6)
ax.axvline(0, color="#999", lw=0.6)
ax.set_title("Rendimientos mensuales: acciones y bitcoin")
ax.set_xlabel("Acciones de EE. UU., rendimiento mensual (%)")
ax.set_ylabel("Bitcoin, rendimiento mensual (%)")
ax.legend(loc="upper left", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch05_2.png"))
plt.close(fig)

# Figura 5-12: cuatro diferencias, intervalos de 95% y banda de la vara
res = R.stats(
    "Q5a",
    {"S1_BTC": X},
    {"S1_BTC": cal},
    {"S1_BTC": dt},
    R.B_MAIN,
    C.rng_for(5, 0, 0, 0),
)
d, D, names = res["S1_BTC"]
j = C.judge(d, D, 0.15)
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.axvspan(
    -0.15, 0.15, color=GRAY, alpha=0.2, label="Vara ±0.15"
)
lab = {
    "BTC-US_EQ": "Bitcoin-acciones",
    "BTC-US_BOND": "Bitcoin-bonos",
    "ETH-US_EQ": "Ether-acciones",
    "ETH-US_BOND": "Ether-bonos",
}
for i, nm in enumerate(names):
    lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
    ax.plot([lo, hi], [i, i], color=BLUE, lw=2.2)
    ax.plot(d[i], i, "o", color=BLUE)
    ax.text(
        hi + 0.03,
        i,
        f"{d[i]:+.2f} [{lo:+.2f}, {hi:+.2f}]",
        va="center",
        fontsize=9,
    )
ax.axvline(0, color="#333", lw=0.8)
ax.set_yticks(range(4))
ax.set_yticklabels([lab[n] for n in names])
ax.set_xlim(-1.3, 2.5)
ax.invert_yaxis()
ax.set_title("Correlación: estrés menos demás meses")
ax.set_xlabel(
    "Diferencia de correlación (multiplicador c = %.2f)" % j["c"]
)
ax.set_ylabel("")
ax.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.25),
    fontsize=9,
    frameon=False,
)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch05_3.png"))
plt.close(fig)

# Figura 5-13: caídas, bitcoin diario; 60/40 y 60/40 + 5% (fin de mes)
daily = pd.read_csv(
    os.path.join(ROOT_ENV, "data8", "daily_close.csv"),
    index_col=0,
    parse_dates=True,
)
b = daily["BTC"].loc["2014-09-01":"2026-06-30"].dropna()
bdd = b / b.cummax() - 1
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.4, 5.0), sharex=True)
a1.fill_between(
    bdd.index, bdd.values * 100, 0, color=OCHRE, alpha=0.35, lw=0
)
a1.plot(bdd.index, bdd.values * 100, color=OCHRE, lw=0.8)
a1.set_title("Caída desde el máximo anterior")
a1.set_ylabel("Bitcoin, diario (%)")
for nm, row, col in (
    ("60/40", C.port_row(1.0, 0, 0, "Q"), GRAY),
    ("60/40 + 5% de bitcoin", C.port_row(0.95, 0.05, 0, "Q"), BLUE),
):
    o = np.empty(len(X))
    C.path_ret(
        X,
        np.arange(len(X)),
        cal,
        *row[:5],
        row[5],
        row[6],
        C.TCOST,
        o,
    )
    v = np.cumprod(1 + o)
    pk = np.maximum.accumulate(np.concatenate([[1.0], v]))[1:]
    a2.plot(
        dt,
        (v / pk - 1) * 100,
        color=col,
        lw=1.4,
        drawstyle="steps-mid",
        label=f"{nm} (mín. {(v / pk - 1).min():.1%})",
    )
a2.set_ylabel("Portafolio, fin de mes (%)")
a2.set_xlabel("Fecha")
a2.legend(loc="lower left", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch05_4.png"))
plt.close(fig)
print("4 figuras: ch05_1.png a ch05_4.png")
