"""Figura del capítulo 35: (1) múltiplo de riesgo KRW - USD con
intervalos simultáneos, (2) la diferencia con otro comportamiento del
tipo de cambio.

Solo lee el resultado guardado (ke.KE2) y las funciones originales de
ke8. DIGITAL_ROOT.
"""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
if not (DR / "engine8" / "ke8.py").is_file():
    print("Sin el motor original, lea la salida en out/.")
    sys.exit(0)
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR",
                      str(HERE.parent / "_work" / "ch35" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import ke8 as K  # noqa: E402

plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"

ke = json.loads((DR / "writing" / "values" / "results_values_plus.json")
                .read_text(encoding="utf-8"))["ke"]["KE2"]
tags = [K.wtag(w).replace(".", "p") for w in K.W8]
xs = np.arange(len(tags))
lab = [f"{w * 100:g}" for w in K.W8]

X = K.panel2().to_numpy(float)
f = X[:, 3]


def dfor(fx):
    Y = X.copy()
    Y[:, 3] = fx
    return K.rm_diff(Y)


rs = np.random.default_rng(7)
perm = np.mean([dfor(f[rs.permutation(len(f))]) for _ in range(200)], axis=0)

fig, ax = plt.subplots(1, 2, figsize=(6.4, 3.5), sharey=True)
ax[0].axhspan(-0.5, 0.5, color=GRAY, alpha=0.18, lw=0)
for i, t in enumerate(tags):
    r = ke[t]
    ax[0].plot([i, i], [r["lo"], r["hi"]], color=BLUE, lw=2)
    ax[0].plot(i, r["d"], "o", color=BLUE, ms=4)
ax[0].axhline(0, color=GRAY, lw=0.8)
ax[0].set_title("Resultado guardado e intervalo", fontsize=10.5)
ax[0].set_ylabel("Múltiplo de riesgo KRW − USD")
ax[1].axhspan(-0.5, 0.5, color=GRAY, alpha=0.18, lw=0)
ax[1].plot(xs, dfor(f), "o-", color=BLUE, ms=3.5, label="Tipo de cambio real")
ax[1].plot(xs, perm, "s--", color=OCHRE, ms=3.5, label="Barajado (sin correlación)")
ax[1].plot(xs, dfor(2 * f), "^:", color=RED, ms=3.5, label="Cambios del tipo x 2")
ax[1].axhline(0, color=GRAY, lw=0.8)
ax[1].set_title("Cambiar el tipo de cambio", fontsize=10.5)
ax[1].legend(frameon=False, fontsize=8)
for a in ax:
    a.set_xticks(xs)
    a.set_xticklabels(lab, fontsize=8.5)
    a.set_xlabel("Peso de bitcoin (%)")
    a.spines[["top", "right"]].set_visible(False)
fig.suptitle("Múltiplo de riesgo en wones − en dólares",
             fontsize=13.5, fontweight="bold")
fig.tight_layout()
(HERE.parent / "figs").mkdir(exist_ok=True)
fig.savefig(HERE.parent / "figs" / "ch35_1.png")
print("guardada ch35_1.png")
