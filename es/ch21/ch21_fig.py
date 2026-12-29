"""Figuras del capítulo 21: (1) quién decide qué en siete sistemas
(diagrama de la tabla de la sección 21.1), (2) tres cuentas según la
tasa al retirar, y la tasa bruta de retiro."""
import sys
from pathlib import Path

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

FONT = Path(os.environ.get("FONT_DIR", ""))  # carpeta de fuentes, opcional
for w in ("400", "700"):
    if (FONT / f"font-{w}.ttf").exists():
        fm.fontManager.addfont(str(FONT / f"font-{w}.ttf"))
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11, "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = Path(__file__).resolve().parent.parent / "figs"

# ---------------------------------------------------------------- Figura 21-1
systems = ["EE. UU. 401(k)", "EE. UU. IRA", "Corea DC·IRP", "Chile AFP",
           "México Afore", "Colombia, Perú", "Brasil cerradas"]
layers = ["Ley o regulador\nfija la lista", "Plan o custodio\narma la oferta",
          "Qué elige\nel ahorrador", "Activos digitales\n(textos leídos)"]
# celdas: (texto, color)
cells = [
    [("solo ley fiscal", GRAY), ("menú del plan", BLUE), ("fondos del menú", GREEN), ("solo si está", OCHRE)],
    [("solo ley fiscal", GRAY), ("custodio", BLUE), ("oferta del custodio", GREEN), ("sin prohibición", OCHRE)],
    [("lista del decreto", BLUE), ("proveedor", GRAY), ("productos listados", GREEN), ("fuera de la lista", RED)],
    [("lista legal", BLUE), ("AFP", GRAY), ("fondos A a E", GREEN), ("no se nombran", RED)],
    [("régimen regulador", BLUE), ("Afore", GRAY), ("según la edad", GRAY), ("no se nombran", RED)],
    [("ley y regulador", BLUE), ("gestora", GRAY), ("tipo de fondo", GREEN), ("lista no abierta", GRAY)],
    [("Resolución Consejo", BLUE), ("fondo", GRAY), ("sin elección", GRAY), ("prohibido 2025-03", RED)],
]
fig, ax = plt.subplots(figsize=(6.4, 4.6))
for i, row in enumerate(cells):
    for j, (t, c) in enumerate(row):
        ax.add_patch(plt.Rectangle((j + 0.04, -i - 0.92), 0.92, 0.84, color=c, alpha=0.16 if c == GRAY else 0.28, lw=0))
        ax.text(j + 0.5, -i - 0.5, t, ha="center", va="center", fontsize=8, color="#111")
for i, s in enumerate(systems):
    ax.text(-0.06, -i - 0.5, s, ha="right", va="center", fontsize=9.2, fontweight="bold")
for j, l in enumerate(layers):
    ax.text(j + 0.5, 0.12, l, ha="center", va="bottom", fontsize=8.8)
ax.set_xlim(-1.3, 4); ax.set_ylim(-7.1, 1.05); ax.axis("off")
ax.set_title("Figura 21-1 Quién decide qué, de la norma al ahorrador",
             pad=4, fontsize=12.5)
fig.text(0.5, 0.01, "Diagrama de la tabla de la sección 21.1 (al 2026-10-10), no es un resultado.", ha="center", fontsize=8.2, color=GRAY)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "ch21_1.png"); plt.close(fig)

# ---------------------------------------------------------------- Figura 21-9
ts = [x / 100 for x in range(0, 41)]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 3.3))
a1.plot([t * 100 for t in ts], [200 * (1 - t) for t in ts], color=BLUE, lw=2, label="Tradicional (diferida)")
a1.plot([t * 100 for t in ts], [156 for _ in ts], color=GREEN, lw=2, ls="--", label="Tipo Roth (22% antes)")
a1.plot([t * 100 for t in ts], [78 + 78 * (1 - 0.22) for _ in ts], color=GRAY, lw=1.6, ls=":", label="Gravable (22% ganancia)")
a1.axvline(22, color=RED, lw=0.8); a1.text(2, 122, "22% al ahorrar", color=RED, fontsize=8.4)
a1.set_xlabel("Tasa al retirar (%)")
a1.set_ylabel("Disponible (de 100 brutos)")
a1.set_title("Valor de tres cuentas", fontsize=11.5); a1.legend(fontsize=8, frameon=False, loc="upper right")
a2.plot([t * 100 for t in ts], [4 / (1 - t) for t in ts], color=BLUE, lw=2)
for t in (0.10, 0.22, 0.32):
    a2.scatter([t * 100], [4 / (1 - t)], color=OCHRE, zorder=3)
    a2.text(t * 100 + 1, 4 / (1 - t) - 0.25, f"{4 / (1 - t):.2f}%", fontsize=8.6)
a2.set_xlabel("Tasa al retirar (%)")
a2.set_ylabel("Tasa bruta de retiro (%)")
a2.set_title("Tasa bruta para 4% neto", fontsize=11.5)
fig.suptitle("Figura 21-9 Aritmética con una tasa de impuesto constante", fontsize=12.5,
             fontweight="bold")
fig.tight_layout()
fig.savefig(OUT / "ch21_2.png"); plt.close(fig)
print("guardadas: ch21_1.png, ch21_2.png")
