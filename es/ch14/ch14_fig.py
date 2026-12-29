"""Figuras del capítulo 14: ch14_1.png (fechas) y ch14_2.png (fuentes).

Defina DIGITAL_ROOT (DIGITAL_WEB opcional). Solo lectura; salida ../figs.
"""

import datetime as dt
import os
import sys
import textwrap

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "Falta DIGITAL_ROOT (book8_digital_asset). Lea la salida guardada."
    )
    sys.exit(0)
WEB = os.environ.get("DIGITAL_WEB") or os.path.join(
    os.path.dirname(os.path.abspath(ROOT_ENV)), "book8_web"
)
sys.path.insert(0, WEB)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import build_digitallab as BL  # noqa: E402

plt.rcParams.update(
    {
        "font.family": "Segoe UI",
        "font.size": 11,
        "axes.titlesize": 13.5,
        "axes.titleweight": "bold",
        "axes.unicode_minus": False,
        "savefig.dpi": 200,
    }
)
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")

EV = [
    ("2025-11-10", "519, 520 adoptadas", BLUE),
    ("2026-02-02", "519, 520 en vigor", BLUE),
    ("2026-04-30", "561 adoptada", OCHRE),
    ("2026-09-23", "589 adoptada", RED),
    ("2026-10-01", "eFX de 561 en vigor\nrige la 589", OCHRE),
    ("2026-10-30", "primera fecha (reemplazada)\nvence registro eFX", GRAY),
    ("2026-11-06", "veto a proveedores\nno autorizados", RED),
]


def fig1():
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.axhline(0, color=GRAY, lw=1)
    for i, (d, lab, col) in enumerate(EV):
        x = dt.date.fromisoformat(d)
        y = [1.0, -1.0, 1.0, -1.0, 1.7, -1.7, 1.0][i]
        ha = ["center", "center", "center", "right", "right", "left", "left"][i]
        ax.plot([x, x], [0, y * 0.8], color=col, lw=1)
        ax.plot(x, 0, "o", color=col, ms=6)
        ax.text(
            x,
            y,
            f"{d[5:]}\n{lab}" if i else f"{d}\n{lab}",
            ha=ha,
            va="center",
            fontsize=8,
            color=col,
        )
    ref = dt.date(2026, 10, 8)
    ax.axvline(ref, color=GREEN, lw=1.5, ls="--")
    ax.text(ref, 2.45, "fecha de referencia 2026-10-08", color=GREEN, ha="center", fontsize=8.5,
            bbox={"fc": "white", "ec": "none", "pad": 2})
    ax.set_ylim(-2.9, 2.6)
    ax.set_yticks([])
    ax.set_xlim(dt.date(2025, 10, 1), dt.date(2027, 1, 31))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.set_xlabel("fecha")
    ax.set_title("Fechas en las resoluciones del banco central de Brasil")
    for s in ("left", "right", "top"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ch14_1.png"))
    plt.close(fig)


def fig2():
    z, ch = BL.load("es")
    rows = ch[14]["tables"][0][1:]
    names = [textwrap.fill(BL.plain(r[0]), 34) for r in rows]
    stat = [BL.plain(r[5]) for r in rows]
    cat = [
        (
            "no leída"
            if s.startswith("no leída")
            else (
                "primaria en parte"
                if s.startswith("primaria en parte")
                else "primaria" if s.startswith("primaria") else "secundaria"
            )
        )
        for s in stat
    ]
    col = {"primaria": BLUE, "primaria en parte": GREEN, "secundaria": OCHRE, "no leída": GRAY}
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    y = list(range(len(rows)))[::-1]
    for yi, n, c in zip(y, names, cat):
        ax.barh(yi, 1, color=col[c])
        ax.text(0.03, yi, c, va="center", color="white", fontsize=9, fontweight="bold")
    ax.set_yticks(y, names, fontsize=8.5)
    ax.set_xticks([])
    ax.set_xlim(0, 1)
    fig.suptitle("Estado de la fuente, fila por fila (tabla del cap. 14)",
                 fontweight="bold", fontsize=13.5)
    ax.set_xlabel("primaria 3 · primaria en parte 2 · secundaria 3 · no leída 1",
                  fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ch14_2.png"))
    plt.close(fig)
    return cat


if __name__ == "__main__":
    fig1()
    print(fig2())
