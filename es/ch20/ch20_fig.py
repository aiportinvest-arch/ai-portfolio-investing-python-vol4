"""Figuras del capítulo 20 a partir de X_coins.json guardado.

  DIGITAL_ROOT = la carpeta book8_digital_asset
Las figuras se guardan en ../figs/. No se calcula ninguna cifra nueva.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.environ.get("DIGITAL_ROOT", "")
RES = os.path.join(ROOT, "results8")
if not ROOT or not os.path.isdir(RES):
    print("No se encontró DIGITAL_ROOT (carpeta book8_digital_asset).")
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")


def J(*p):
    with open(os.path.join(RES, *p), encoding="utf-8") as f:
        return json.load(f)


X = J("main_x", "X_coins.json")
R = X["rows"]
coins = X["included"]

# Figure 1: variance share of a 5% slice, coin vs bitcoin (bar)
names = ["BTC", "ETH"] + coins + ["Canasta"]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
for i, k in enumerate(names):
    o = X["basket"]["own"] if k == "Canasta" else R[k]["own"]
    b = X["basket"]["btc_same_months"] if k == "Canasta" else R[k].get("btc_same_months")
    if b:
        ax.bar(i, b["share5"]["est"] * 100, width=0.6, color=BLUE, alpha=0.30, lw=0)
    s = o["share5"]
    ax.plot([i, i], [s["lo"] * 100, s["hi"] * 100], color=GRAY, lw=2)
    ax.plot(i, s["est"] * 100, "o", color=RED if k not in ("BTC", "ETH") else BLUE, ms=6)
ax.axhline(5, color=GRAY, ls=":", lw=1)
ax.text(len(names) - 0.6, 6, "peso en dinero 5%", ha="right", va="bottom", fontsize=9, color=GRAY)
ax.set_xticks(range(len(names)))
ax.set_xticklabels(names, fontsize=9.5)
ax.set_ylabel("Parte de la varianza del 60/40 (%)")
ax.set_ylim(0, 100)
ax.set_title("Parte de la varianza, porción de 5%: moneda y BTC (barra)",
             fontsize=11.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch20_1.png"), dpi=200)
plt.close(fig)

# Figure 2: volatility vs 60/40 correlation, dot size = share
fig, ax = plt.subplots(figsize=(6.4, 3.9))
for k in ["BTC", "ETH"] + coins:
    o = R[k]["own"]
    x, y = o["corr_6040"]["est"], o["vol"]["est"] * 100
    ax.scatter(x, y, s=o["share5"]["est"] * 600, color=BLUE if k in ("BTC", "ETH") else RED,
               alpha=0.55, lw=0)
    ax.annotate(k, (x, y), textcoords="offset points", xytext=(7, 4), fontsize=9)
for k in coins:
    b = R[k]["btc_same_months"]
    ax.scatter(b["corr_6040"]["est"], b["vol"]["est"] * 100, s=b["share5"]["est"] * 600,
               facecolors="none", edgecolors=GRAY, lw=0.8)
ax.set_xlabel("Correlación mensual con 60/40")
ax.set_ylabel("Volatilidad anual (%)")
ax.set_xlim(0.0, 0.55)
ax.set_ylim(0, 400)
ax.text(0.53, 380, "círculo abierto: BTC en los meses de la moneda\ntamaño: parte de una porción de 5%",
        ha="right", va="top", fontsize=9, color=GRAY)
ax.set_title("Baja correlación, alta volatilidad: más parte", fontsize=12.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch20_2.png"), dpi=200)
plt.close(fig)
print("ok")
