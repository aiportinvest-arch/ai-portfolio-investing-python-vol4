"""Figuras del capítulo 12: (1) línea de tiempo de las fechas de la
tabla de hechos, (2) tipos de fila por grupo del apéndice (tablas de
fin de capítulo del libro original)."""

import datetime as dt
import os
import sys

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "writing", "es_v2")
):
    print(
        "Sin el motor original, lea la salida guardada. (Defina"
        " DIGITAL_ROOT: la carpeta book8_digital_asset.)"
    )
    sys.exit(0)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import ch12_real as R  # noqa: E402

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

# (1) línea de tiempo: color = tipo de fuente (azul primaria, ocre
# secundaria, gris no confirmado)
EV = [
    (dt.date(2021, 9, 1), "Ley de bitcoin en vigor (2021-09)", GRAY),
    (dt.date(2024, 6, 30), "Encuesta: 8.1% de uso (2024)", OCHRE),
    (dt.date(2025, 1, 29), "Reforma 2025-01-29", OCHRE),
    (dt.date(2025, 2, 26), "Programa FMI 2025-02-26", BLUE),
    (dt.date(2025, 11, 15), "~7,474 BTC informados (2025-11)", OCHRE),
    (dt.date(2026, 10, 1), "Revisiones 2026-10-01", BLUE),
    (dt.date(2028, 6, 26), "Fin de 40 meses", BLUE),
]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.axhline(0, color=GRAY, lw=1)
ax.axvspan(
    dt.date(2025, 2, 26),
    dt.date(2028, 6, 26),
    color=BLUE,
    alpha=0.07,
)
ax.axvline(dt.date(2026, 10, 8), color=RED, lw=1, ls="--")
ax.text(
    dt.date(2026, 10, 8),
    -3.05,
    " referencia 2026-10-08",
    color=RED,
    fontsize=8.5,
)
lv = [1.0, 1.3, 2.2, -2.2, -1.0, 2.6, -1.9]
for (d, lab, c), y in zip(EV, lv):
    ax.plot([d, d], [0, y], color=c, lw=1)
    ax.plot(d, 0, "o", color=c, ms=5)
    ha = (
        "right"
        if (
            d > dt.date(2027, 1, 1)
            or lab.startswith(("Encuesta", "Programa", "Revisiones"))
        )
        else "left"
    )
    ax.text(
        d,
        y + (0.12 if y > 0 else -0.12),
        lab,
        color=c,
        fontsize=8.5,
        ha=ha,
        va="bottom" if y > 0 else "top",
    )
ax.set_ylim(-3.2, 3.3)
ax.set_yticks([])
ax.set_xlim(dt.date(2021, 3, 1), dt.date(2028, 12, 31))
for s in ("left", "right", "top"):
    ax.spines[s].set_visible(False)
ax.set_title("El Salvador y bitcoin: fechas de la tabla")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch12_1.png"))
plt.close(fig)

# (2) row types by group
kinds = {}
for n in range(1, 34):
    kinds[n] = [R.kind_of(r[1]) for r in R.md_tables(n)[-1][2]]
NAMES = {
    "risk": "Riesgo y diversificación",
    "last": "¿Dura? ¿Cuánto es suficiente?",
    "rules": "Reglas, ciclos y costos",
    "latam": "América Latina",
    "accts": "Cuentas de jubilación",
    "spend": "Gasto y retiros",
    "law": "Ley y ubicación",
    "limits": "Límites y veredicto",
}
labs, v, ns, fa = [], [], [], []
for g, nums in R.GROUPS:
    labs.append(NAMES[g])
    v.append(sum(kinds[x].count("verdict") for x in nums))
    ns.append(sum(kinds[x].count("notshown") for x in nums))
    fa.append(sum(kinds[x].count("facts") for x in nums))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
y = list(range(len(labs)))[::-1]
ax.barh(y, v, color=BLUE, label="verdict (ningún patrón)")
ax.barh(y, ns, left=v, color=GRAY, label="no demostrado")
ax.barh(
    y,
    fa,
    left=[a + b for a, b in zip(v, ns)],
    color=OCHRE,
    label="hechos, escenarios, descripciones",
)
ax.set_yticks(y)
ax.set_yticklabels(labs)
ax.set_xlabel("Filas en las tablas de fin de capítulo")
ax.set_title("Tipos de fila por grupo")
ax.legend(
    frameon=False,
    fontsize=9,
    loc="lower right",
    bbox_to_anchor=(1.0, 0.0),
)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch12_2.png"))
plt.close(fig)
print("ok")
