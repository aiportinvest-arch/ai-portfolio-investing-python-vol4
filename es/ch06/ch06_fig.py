"""Figuras del capítulo 6 con datos reales y las funciones originales.
Requiere DIGITAL_ROOT."""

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
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
X, dt = Xs["S1_BTC"], dates["S1_BTC"]
ph = Q.phases(dt)
lr = np.log1p(X[:, 3])

# figura: rendimientos log. mensuales por año tras el halving
col = {1: BLUE, 2: GRAY, 3: OCHRE, 4: GREEN}
fig, ax = plt.subplots(figsize=(6.4, 3.5))
for k in (1, 2, 3, 4):
    m = ph == k
    ax.bar(
        dt[m],
        lr[m] * 100,
        width=25,
        color=col[k],
        label=f"Año {k} (media {lr[m].mean() * 100:+.1f}%)",
    )
for h in Q.HALVINGS[1:]:
    ax.axvline(pd.Timestamp(h + "-01"), color=RED, lw=1, ls="--")
ax.axhline(0, color="#333", lw=0.6)
ax.set_title("Bitcoin: rendimiento log. mensual y halving")
ax.set_xlabel("Mes (línea roja discontinua: halving)")
ax.set_ylabel("Rendimiento log. mensual (%)")
ax.set_ylim(-78, 60)
ax.legend(loc="lower left", fontsize=8.5, ncol=2, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch06_1.png"))
plt.close(fig)

# figura: diferencias por año del halving con intervalos
res = R.stats(
    "Q6a", Xs, cals, dates, R.B_MAIN, C.rng_for(7, 0, 0, 0)
)
d, D, names = res["S1_BTC"]
j = C.judge(d, D, 0.02)
fig, ax = plt.subplots(figsize=(6.4, 2.9))
ax.axvspan(
    -2, 2, color=GRAY, alpha=0.2, label="Vara ±2 puntos al mes"
)
for i in range(4):
    lo, hi = (d[i] - j["c"] * j["s"][i]) * 100, (
        d[i] + j["c"] * j["s"][i]
    ) * 100
    ax.plot([lo, hi], [i, i], color=BLUE, lw=2.2)
    ax.plot(d[i] * 100, i, "o", color=BLUE)
    ax.text(
        hi + 0.4,
        i,
        f"{d[i] * 100:+.1f} [{lo:+.1f}, {hi:+.1f}]",
        va="center",
        fontsize=9,
    )
ax.axvline(0, color="#333", lw=0.8)
ax.set_yticks(range(4))
ax.set_yticklabels([f"Año {k}" for k in (1, 2, 3, 4)])
ax.invert_yaxis()
ax.set_xlim(-18, 34)
ax.set_title("Cada año tras un halving menos los demás")
ax.set_xlabel(
    "Diferencia del rend. log. mensual (puntos, c = %.2f)" % j["c"]
)
ax.set_ylabel("")
ax.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.27),
    fontsize=9,
    frameon=False,
)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch06_2.png"))
plt.close(fig)

# figura: d e intervalo de las 16 reglas
res = R.stats(
    "Q6b", Xs, cals, dates, R.B_MAIN, C.rng_for(8, 0, 0, 0)
)
d, D, names = res["S1"]
j = C.judge(d, D, 0.10)
fig, ax = plt.subplots(figsize=(6.4, 5.0))
ax.axvspan(
    -0.10, 0.10, color=GRAY, alpha=0.2, label="Vara ±0.10"
)
for i, nm in enumerate(names):
    lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
    c_ = BLUE if nm.startswith("BTC") else OCHRE
    ax.plot([lo, hi], [i, i], color=c_, lw=2)
    ax.plot(d[i], i, "o", color=c_, ms=4)
ax.axvline(0, color="#333", lw=0.8)
ax.set_yticks(range(16))
ax.set_yticklabels(
    [
        n.replace("BTC_", "Bitcoin ").replace("ETH_", "Ether ")
        for n in names
    ],
    fontsize=8.5,
)
ax.invert_yaxis()
ax.set_title("Regla de tendencia menos mediana al azar")
ax.set_xlabel(
    "Diferencia de razón de Sharpe (multiplicador c = %.2f)" % j["c"]
)
ax.set_ylabel("")
ax.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.2),
    fontsize=9,
    frameon=False,
)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch06_3.png"))
plt.close(fig)

# figura: distribución de controles de BTC_MA6
rng = C.rng_for(8, 0, 0, 0)
U = rng.random(
    (R.B_MAIN, max(len(Xs["S1_BTC"]), len(Xs["S1_ETH"])))
)
r, tb = X[:, 3], X[:, 2]
n = len(r)
pos = Q._rule_pos(r, 0, 6, 12)
s_rule = Q._sh(Q._timed(r, tb, pos, 12, C.CCOST), tb, 12, n)
bh = Q._sh(Q._timed(r, tb, np.ones(n), 12, C.CCOST), tb, 12, n)
ctl = np.empty(R.B_MAIN)
Q._controls(r, tb, pos, 12, U[:, :n], C.CCOST, ctl)
fig, ax = plt.subplots(figsize=(6.4, 3.3))
ax.hist(
    ctl,
    bins=50,
    color=GRAY,
    alpha=0.8,
    label="1999 controles de momento al azar",
)
ax.axvline(
    np.median(ctl),
    color="#333",
    lw=1.2,
    label=f"Mediana de controles {np.median(ctl):.3f}",
)
ax.axvline(
    s_rule,
    color=BLUE,
    lw=2,
    label=f"Regla de promedio de 6 meses {s_rule:.3f}",
)
ax.axvline(
    bh, color=RED, lw=1.5, ls="--", label=f"Mantener siempre {bh:.3f}"
)
ax.set_title("Bitcoin: regla de 6 meses y sus controles")
ax.set_xlabel(
    "Razón de Sharpe anualizada (2015-09 a 2026-06, costo 0.2%)"
)
ax.set_ylabel("Número de controles")
ax.legend(loc="upper left", fontsize=8.5, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch06_4.png"))
plt.close(fig)
print("4 figuras: ch06_1.png a ch06_4.png")
