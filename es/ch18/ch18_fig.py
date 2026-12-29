"""Figuras del capítulo 18, dibujadas con los resultados guardados.

  DIGITAL_ROOT = carpeta book8_digital_asset
Las figuras van a ../figs/. No se calculan cifras nuevas.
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


V8 = J("main_c", "V8_retire.json")
XA = J("main_x", "X_accounts.json")
WK = ["w0", "w1", "w2", "w3", "w5", "w7p5", "w10", "w15"]
WX = [0, 1, 2, 3, 5, 7.5, 10, 15]
BEL = {"history": "Sigue su rend. extra", "equal_mean": "Gana como las acciones"}

# Figura 1: dos creencias x cuatro impuestos, ruina por peso
fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.6), sharey=True)
TAX = (("t0", "sin impuesto", BLUE), ("t10", "10%", GREEN),
       ("t22", "22%", OCHRE), ("t32", "32%", RED))
for ax, s in zip(axs, BEL):
    for t, lab, col in TAX:
        ax.plot(WX, [XA[s][k]["ruin_" + t] * 100 for k in WK], "o-", ms=3.5,
                color=col, lw=1.4, label=lab)
    ax.set_title(BEL[s], fontsize=11)
    ax.set_xlabel("Peso de bitcoin (%)")
    ax.grid(alpha=0.3)
axs[0].set_ylabel("Prob. de quedarse sin dinero (%)")
axs[0].legend(fontsize=8.5, loc="upper right", title="impuesto al retiro", title_fontsize=8.5)
fig.suptitle("Quedarse sin dinero: peso, creencia e impuesto", fontsize=13.5, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch18_1.png"), dpi=200)
plt.close(fig)

# Figura 2: riqueza al jubilarse (mediana, percentil 10)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for s, col in (("history", BLUE), ("equal_mean", OCHRE)):
    ax.plot(WX, [V8[s][k]["w360_med"] for k in WK], "o-", color=col, ms=4,
            label=BEL[s] + ": mediana")
    ax.plot(WX, [V8[s][k]["w360_p10"] for k in WK], "s--", color=col, ms=3.5,
            label=BEL[s] + ": pct 10")
ax.axhline(30, color=GRAY, lw=0.9, ls=":")
ax.text(0.3, 31.5, "total aportado: 30", ha="left", fontsize=9, color=GRAY)
ax.set_yscale("log")
ax.set_yticks([30, 50, 100, 200, 400])
ax.set_yticklabels(["30", "50", "100", "200", "400"])
ax.set_xlabel("Peso de bitcoin (%)")
ax.set_ylabel("Riqueza (aporte anual = 1)")
ax.set_title("Riqueza a la jubilación tras 30 años")
ax.legend(fontsize=8.5, loc="upper left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch18_2.png"), dpi=200)
plt.close(fig)

# Figura 3: prob. de caída mayor que 30% en los últimos 5 años
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for s, col in (("history", BLUE), ("equal_mean", OCHRE)):
    ax.plot(WX, [V8[s][k]["dd_gt30"] * 100 for k in WK], "o-", color=col,
            label=BEL[s])
ax.set_xlabel("Peso de bitcoin (%)")
ax.set_ylabel("Probabilidad (%)")
ax.set_title("Caída mayor que 30% en los últimos 60 meses")
ax.legend(fontsize=9, loc="upper left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch18_3.png"), dpi=200)
plt.close(fig)
print("Se guardaron 3 figuras:  ch18_1.png, ch18_2.png, ch18_3.png")
