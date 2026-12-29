"""Figuras del capítulo 30: la matriz de cinco puertas (palabras de estado
de ch30_try.py) y la dispersión de la alternativa descartada.
"""
import itertools
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch30_try as T  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

FIGS = os.path.join(HERE, "..", "figs")
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "figure.dpi": 200})
GRAY, RED, GREEN, OCHRE = "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
COL = {"abierta": GREEN, "cerrada": RED, "no nombrado": "#e8a09a",
       "depende": OCHRE, "no examinado": "#d9c38a", "n/a": "#eeeeee"}
LAB = {"abierta": "Abierta", "cerrada": "Cerrada", "no nombrado": "No\nnombrado",
       "depende": "Depende", "no examinado": "No\nexaminado",
       "n/a": "\u2014"}
GLAB = ["1. Ley y\nregulación", "2. Menú del\nplan o prov.",
        "3. Producto\ny custodia", "4. Impuestos\ny retiros",
        "5. Costo\ny riesgo"]

accts = list(T.M)
fig, ax = plt.subplots(figsize=(6.4, 4.4))
for j, a in enumerate(accts):
    st = T.M[a]
    g, _ = T.first_stop(st)
    for i, s in enumerate(st):
        y = len(T.GATES) - 1 - i
        ax.add_patch(Rectangle((j, y), 0.94, 0.9, color=COL[s]))
        ink = "white" if s in ("abierta", "cerrada", "depende") else "#222"
        ax.text(j + 0.47, y + 0.45, LAB[s], ha="center", va="center",
                fontsize=8.5, color=ink)
        if T.GATES[i] == g:
            ax.add_patch(Rectangle((j - 0.02, y - 0.02), 0.98, 0.94,
                                   fill=False, lw=2.2, ec="#111"))
ax.set_xlim(-0.05, len(accts))
ax.set_ylim(-0.1, len(T.GATES))
ax.set_xticks([j + 0.47 for j in range(len(accts))])
ax.set_xticklabels(["EE. UU.\n401(k)", "EE. UU.\nIRA", "Corea\nDC, IRP",
                    "Chile,\nMéxico", "Brasil\ncerradas"],
                   fontsize=8.5)
ax.set_yticks([len(T.GATES) - 1 - i + 0.45
               for i in range(len(T.GATES))])
ax.set_yticklabels(GLAB, fontsize=8.5)
ax.set_xlabel("Cuenta (borde grueso = primera puerta donde se detiene)")
ax.set_title("Cinco puertas de la ley a un producto en portafolio", fontsize=12.5)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch30_1.png"))
plt.close(fig)

grid = [0.3, 0.5, 0.7, 0.9]
pairs = sorted(((a * b, a, b)
                for a, b in itertools.product(grid, grid)),
               key=lambda x: x[0])
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.bar(range(len(pairs)), [p[0] for p in pairs],
       color=[RED if (p[1], p[2]) == (0.5, 0.5) else GRAY
              for p in pairs])
ax.set_xticks(range(len(pairs)))
ax.set_xticklabels([f"{p[1]}\n\u00d7{p[2]}" for p in pairs],
                   fontsize=7)
ax.set_ylabel("'Probabilidad' de la cadena")
ax.set_xlabel("Cifras elegidas para puerta 2 \u00d7 puerta 3"
              " (1, 4, 5 = 1)")
ax.set_title("Descartada: las cifras elegidas deciden",
             fontsize=12.5)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch30_2.png"))
plt.close(fig)
print("Guardadas 2 figuras: ch30_1.png ch30_2.png")
