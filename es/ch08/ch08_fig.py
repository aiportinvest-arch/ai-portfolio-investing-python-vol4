"""Figuras del capítulo 8: (1) filas por clase (data-kind) en las tablas
del apéndice de las páginas en tres idiomas (solo lee los index.html
construidos, junto a DIGITAL_ROOT); (2) órdenes inventadas con los
supuestos de ch08_try.py (corte 1 p.m., 2 días hábiles).
"""

import os
import re
import sys
from datetime import date, datetime, timedelta

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "Falta DIGITAL_ROOT (carpeta book8_digital_asset). Sin el motor, lea la salida guardada en out/."
    )
    sys.exit(0)
SITE = os.environ.get(
    "DIGITAL_SITE",
    os.path.join(
        os.path.dirname(os.path.abspath(ROOT_ENV)),
        "digitallab",
        "site",
    ),
)
FIGS = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "figs",
)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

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

# Figura 8-6: filas por clase e idioma
cnt = {}
for lg in ("ko", "en", "es"):
    s = open(
        os.path.join(SITE, lg, "index.html"), encoding="utf-8"
    ).read()
    ks = re.findall(r'<tr data-kind="(\w+)">', s)
    cnt[lg] = [
        ks.count(k) for k in ("verdict", "notshown", "facts")
    ]
fig, ax = plt.subplots(figsize=(6.4, 3.0))
labs = {"ko": "Coreano", "en": "Inglés", "es": "Español"}
cols = (BLUE, GRAY, OCHRE)
names = (
    "Veredictos y hallazgos",
    "«No demostrado»",
    "Hechos, escenarios, descripciones",
)
for i, lg in enumerate(("ko", "en", "es")):
    left = 0
    for j, v in enumerate(cnt[lg]):
        ax.barh(
            i,
            v,
            left=left,
            color=cols[j],
            label=names[j] if i == 0 else None,
        )
        ax.text(
            left + v / 2,
            i,
            str(v),
            ha="center",
            va="center",
            color="white",
            fontsize=10,
        )
        left += v
    ax.text(
        left + 0.6, i, f"total {left}", va="center", fontsize=10
    )
ax.set_yticks(range(3), [labs[k] for k in ("ko", "en", "es")])
ax.invert_yaxis()
ax.set_xlim(0, 52)
ax.set_xlabel("Filas en las tablas por capítulo del apéndice")
ax.set_title("Un mismo libro, clasificado distinto por idioma")
ax.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.24),
    ncol=2,
    fontsize=8.5,
    frameon=False,
)
fig.subplots_adjust(left=0.14, right=0.97, top=0.88, bottom=0.38)
fig.savefig(os.path.join(FIGS, "ch08_2.png"))
plt.close(fig)

# Figura 8-1: hora de la orden y llegada del efectivo (órdenes
# inventadas, solo fines de semana)


def nb(d):
    d += timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


orders = [
    datetime(2026, 10, 5, 9),
    datetime(2026, 10, 5, 14, 30),
    datetime(2026, 10, 9, 12, 59),
    datetime(2026, 10, 9, 13),
    datetime(2026, 10, 10, 10),
]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
base = datetime(2026, 10, 5)
for d in range(12):
    day = base + timedelta(days=d)
    if day.weekday() >= 5:
        ax.axvspan(d, d + 1, color="#eef0f4", zorder=0)
for i, t in enumerate(orders):
    td = (
        t.date()
        if (t.weekday() < 5 and t.hour < 13)
        else nb(t.date())
    )
    a2 = nb(nb(td))
    x0 = (t - base).total_seconds() / 86400
    x1 = (
        datetime.combine(a2, datetime.min.time()) - base
    ).total_seconds() / 86400
    xt = (
        datetime.combine(td, datetime.min.time()) - base
    ).total_seconds() / 86400
    ax.plot([x0, x1], [i, i], color=GRAY, lw=2, zorder=1)
    ax.scatter(
        [x0],
        [i],
        color=RED,
        zorder=3,
        s=26,
        label="Orden" if i == 0 else None,
    )
    ax.scatter(
        [xt + 0.5],
        [i],
        color=OCHRE,
        marker="s",
        zorder=3,
        s=26,
        label="Día de operación" if i == 0 else None,
    )
    ax.scatter(
        [x1],
        [i],
        color=BLUE,
        marker="D",
        zorder=3,
        s=26,
        label="Efectivo (2 días hábiles)" if i == 0 else None,
    )
    ax.text(
        x1 + 0.15, i, f"{x1 - x0:.1f} d", va="center", fontsize=9
    )
ax.set_yticks(range(5), [f"{t:%m-%d %H:%M}" for t in orders])
ax.invert_yaxis()
ax.set_xticks(
    [d + 0.5 for d in range(12)],
    [
        "lun mar mié jue vie sáb dom".split()[
            (base + timedelta(days=d)).weekday()
        ]
        for d in range(12)
    ],
)
ax.set_xlim(0, 12)
ax.set_xlabel("Días desde el lunes 2026-10-05 (gris: fin de semana)")
ax.set_title("Corte 1 p.m. y 2 días hábiles: orden y efectivo")
ax.legend(loc="upper right", fontsize=8.5, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch08_1.png"))
plt.close(fig)
print("Guardado: ch08_1.png, ch08_2.png", cnt)
