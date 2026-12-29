"""Figuras del capítulo 29: los resultados guardados (X_vj.json) y la
corrida de sensibilidad de esta edición (_work/ch29/sens.json).

Uso: variable de entorno DIGITAL_ROOT (carpeta book8_digital_asset).
La carpeta original solo se lee.
"""
import json
import os
import sys

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print("Sin el motor original, lea la salida guardada"
          " (falta DIGITAL_ROOT).")
    sys.exit(0)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "..", "figs")
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "figure.dpi": 200})
BLUE, GRAY, RED = "#1f4e9c", "#6b7280", "#c0392b"
GREEN, OCHRE = "#2e8b57", "#b8860b"

vj = json.load(open(os.path.join(
    ROOT_ENV, "results8", "main_x", "X_vj.json"), encoding="utf-8"))
sens = json.load(open(os.path.join(
    HERE, "..", "_work", "ch29", "sens.json"), encoding="utf-8"))

# Figura 29-2: resultados guardados, nivel E, impuesto 0
rows = [("none", "btc", "Sin\nchoque"),
        ("m300", "btc", "5 años\nantes,\nbitcoin"),
        ("m300", "joint", "5 años\nantes,\n+ acc."),
        ("m366", "btc", "Primer\naño,\nbitcoin"),
        ("m366", "joint", "Primer\naño,\n+ acc."),
        ("m480", "btc", "Año\ndiez,\nbitcoin"),
        ("m480", "joint", "Año\ndiez,\n+ acc.")]
v0 = [vj["shock"][a][b]["equal"]["w0"]["t0"]["p_short"] * 100
      for a, b, _ in rows]
v5 = [vj["shock"][a][b]["equal"]["w5"]["t0"]["p_short"] * 100
      for a, b, _ in rows]
fig, ax = plt.subplots(figsize=(6.4, 4.2))
x = range(len(rows))
ax.bar([i - 0.2 for i in x], v0, 0.4, color=GRAY, label="Bitcoin 0%")
ax.bar([i + 0.2 for i in x], v5, 0.4, color=BLUE, label="Bitcoin 5%")
for i, (a, b) in enumerate(zip(v0, v5)):
    ax.text(i - 0.2, a + 0.3, f"{a:.1f}", ha="center", fontsize=7.5,
            color=GRAY)
    ax.text(i + 0.2, b + 0.3, f"{b:.1f}", ha="center", fontsize=7.5,
            color=BLUE)
ax.set_xticks(list(x))
ax.set_xticklabels([r[2] for r in rows], fontsize=8)
ax.set_ylabel("Vidas con faltante (%)")
ax.set_xlabel("Momento y tipo de choque")
ax.set_title("Pérdida en momento fijo: bitcoin como las acciones",
             fontsize=12.5)
ax.legend(frameon=False, fontsize=9)
ax.set_ylim(0, 25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch29_1.png"))
plt.close(fig)

# Figura 29-4: mover el mes del choque
m = sens["months"]
yrs = [(k - 360) / 12 for k in m]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.plot(yrs, [v * 100 for v in sens["B"]["joint_w5"]], "o-", color=RED,
        label="Con acciones, bitcoin 5%")
ax.plot(yrs, [v * 100 for v in sens["B"]["joint_w0"]], "s-",
        color=OCHRE, label="Con acciones, bitcoin 0%")
ax.plot(yrs, [v * 100 for v in sens["B"]["btc_w5"]], "^-", color=BLUE,
        label="Solo bitcoin, bitcoin 5%")
ax.axhline(13.13, color=BLUE, lw=0.8, ls=":")
ax.axhline(9.51, color=GRAY, lw=0.8, ls=":")
ax.text(20.5, 12.65, "sin choque, 5%", fontsize=8, color=BLUE,
        ha="center")
ax.text(20.5, 9.65, "sin choque, 0%", fontsize=8, color=GRAY,
        ha="center")
ax.set_ylim(9, 22.5)
ax.axvline(0, color=GRAY, lw=0.8)
ax.set_xlabel("Momento del choque (años desde la jubilación; negativo = antes)")
ax.set_ylabel("Vidas con faltante (%)")
ax.set_title("El momento importa: duele más cerca de jubilarse",
             fontsize=12.5)
ax.legend(frameon=False, fontsize=8.5, loc="upper right",
          bbox_to_anchor=(1.0, 0.93))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch29_2.png"))
plt.close(fig)

# Figura 29-3: tamaño, duración y peso
ws = [w * 100 for w in sens["weights"]]
A = sens["A"]
base = A["Sin choque"]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
sty = [("BTC -50%", GREEN, "o"), ("BTC -70%", BLUE, "s"),
       ("BTC -90%", OCHRE, "^"), ("BTC -70% 3 meses", "#5b3f8c", "D"),
       ("BTC -70%+acc. -20%", RED, "v")]
for nm, c, mk in sty:
    ax.plot(ws, [(a - b) * 100 for a, b in zip(A[nm], base)],
            marker=mk, color=c, label=nm)
ax.set_xlabel("Peso de bitcoin (%)")
ax.set_ylabel("Aumento sobre sin choque (puntos)")
ax.set_title("Choque el primer año: tamaño, duración y peso")
ax.legend(frameon=False, fontsize=8.5)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch29_3.png"))
plt.close(fig)
print("Guardadas 3 figuras: ch29_1.png ch29_2.png ch29_3.png")
