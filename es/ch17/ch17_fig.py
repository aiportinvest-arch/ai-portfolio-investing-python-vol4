"""Figuras del capítulo 17, dibujadas con los resultados guardados.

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
RES = os.path.join(ROOT, "results8", "main_c")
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


def wt(w):
    return "w" + f"{w:g}".replace(".", "p")


W7 = [1, 2, 3, 5, 7.5, 10, 15]

# Figura 1: ganancia de EC por peso, aversión 1, 2, 4, 6.5
fig, ax = plt.subplots(figsize=(6.4, 4.2))
LINES = (("g1", BLUE, -0.3), ("g2", GREEN, -0.1), ("g4", OCHRE, 0.1),
         ("g6p5", RED, 0.3))
for g, col, off in LINES:
    rs = [J("V6", f"{g}_{wt(w)}.json") for w in W7]
    xs = [w + off for w in W7]
    ds = [r["d"] * 100 for r in rs]
    ax.vlines(xs, [r["lo"] * 100 for r in rs], [r["hi"] * 100 for r in rs],
              color=col, lw=1.4, alpha=0.75)
    ax.plot(xs, ds, "-", color=col, lw=1.2,
            label="aversión al riesgo " +  g[1:].replace("p", "."))
    for x, dv, r in zip(xs, ds, rs):
        face = col if r["label"] else "white"
        ax.scatter(x, dv, facecolor=face, edgecolor=col, s=32, zorder=3)
ax.axhspan(-0.25, 0.25, color=GRAY, alpha=0.25, lw=0)
ax.axhline(0, color=GRAY, lw=0.8)
ax.set_xlabel("Peso de bitcoin (%)")
ax.set_ylabel("Ganancia de EC sobre 60/40 (puntos al año)")
ax.set_title("Ganancia de EC por peso, intervalos simultáneos 95%")
ax.legend(fontsize=9, loc="upper left")
ax.text(13.6, -0.6, "vara ±0.25", fontsize=8.5, color=GRAY, va="top", ha="right")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch17_1.png"), dpi=200)
plt.close(fig)

# Figura 2: mejor peso en retrospectiva y rango bootstrap
d = J("V6_desc.json")
g = d["gammas"]
x = range(len(g))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.fill_between(x, [v * 100 for v in d["wstar_lo"]],
                [v * 100 for v in d["wstar_hi"]], color=BLUE, alpha=0.15,
                lw=0, label="rango bootstrap de 95%")
ax.plot(x, [v * 100 for v in d["wstar"]], "o-", color=BLUE,
        label="mejor peso en esta historia")
ax.axhline(40, color=GRAY, ls="--", lw=0.9)
ax.text(len(g) - 1, 41, "techo de la cuadrícula 40%", ha="right", fontsize=9, color=GRAY)
ax.set_xticks(list(x))
ax.set_xticklabels([f"{v:g}" for v in g], fontsize=8.5, rotation=45)
ax.set_xlabel("Aversión al riesgo")
ax.set_ylabel("Peso de bitcoin (%)")
ax.set_ylim(-2, 46)
ax.set_title("Mejor peso en retrospectiva (descripción)")
ax.legend(fontsize=9, loc="lower left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch17_2.png"), dpi=200)
plt.close(fig)

# Figura 3: las dos reglas fuera de muestra
fig, ax = plt.subplots(figsize=(6.4, 3.6))
gs = ["g2", "g4", "g6p5", "g10"]
RULES = (("choose", BLUE, -0.12, "peso elegido con 60 meses"),
         ("fixed5", OCHRE, 0.12, "5% fijo"))
for rule, col, off, name in RULES:
    for i, gg in enumerate(gs):
        r = J("V7", f"{rule}_{gg}.json")
        ax.vlines(i + off, r["lo"] * 100, r["hi"] * 100, color=col, lw=2)
        ax.scatter(i + off, r["d"] * 100, facecolor="white", edgecolor=col,
                   s=36, zorder=3, label=name if i == 0 else None)
ax.axhspan(-0.25, 0.25, color=GRAY, alpha=0.3, lw=0)
ax.axhline(0, color=GRAY, lw=0.8)
ax.set_xticks(range(4))
ax.set_xticklabels(["aversión 2", "4", "6.5", "10"])
ax.set_ylabel("EC fuera de muestra − 60/40 (puntos al año)")
ax.set_ylim(-21, 23)
ax.set_title("Diferencia de EC fuera de muestra, intervalos 95%")
ax.legend(fontsize=9, loc="lower left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch17_3.png"), dpi=200)
plt.close(fig)
print("Se guardaron 3 figuras:  ch17_1.png, ch17_2.png, ch17_3.png")
