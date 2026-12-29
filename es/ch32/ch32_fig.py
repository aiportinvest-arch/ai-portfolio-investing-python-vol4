"""Figura del capítulo 32: filas bajo cada botón por grupo (tabla 1 de
ch32_real_out.txt)."""
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "..", "figs")
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "figure.dpi": 200})
BLUE, GRAY, OCHRE = "#1f4e9c", "#6b7280", "#b8860b"
NAME = {"risk": "Riesgo y\ndiversificación", "last": "¿Dura?",
        "rules": "Reglas, ciclos, costos", "latam": "América Latina",
        "accts": "Cuentas de jubilación",
        "spend": "Gasto y retiros",
        "law": "Ley y ubicación", "limits": "Límites y veredicto"}

txt = open(os.path.join(HERE, "ch32_real_out.txt"),
           encoding="utf-8").read()
rows = re.findall(r"^  (\w+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\(cap:filas",
                  txt, re.M)
labs = [NAME[r[0]] for r in rows][::-1]
v, s, f = ([int(r[i]) for r in rows][::-1] for i in (1, 2, 3))
fig, ax = plt.subplots(figsize=(6.4, 4.2))
y = range(len(labs))
ax.barh(y, v, color=BLUE, label="Veredictos y hallazgos")
ax.barh(y, s, left=v, color=OCHRE, label="\u00abNo demostrado\u00bb")
ax.barh(y, f, left=[a + b for a, b in zip(v, s)], color=GRAY,
        label="Hechos, escenarios y descripciones")
for i in y:
    x = 0
    for val in (v[i], s[i], f[i]):
        if val:
            ax.text(x + val / 2, i, str(val), ha="center", va="center",
                    color="white", fontsize=9)
        x += val
ax.set_yticks(list(y))
ax.set_yticklabels(labs, fontsize=9.5)
ax.set_xlim(0, 9)
ax.set_xlabel("Filas de las tablas de cierre (capítulos 1-33)")
ax.set_title("Apéndice: filas que quedan bajo cada botón", fontsize=12.5)
ax.legend(frameon=False, fontsize=8.5, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch32_1.png"))
plt.close(fig)
print("Figura guardada: ch32_1.png", rows)
