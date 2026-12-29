"""Chapter 36 figure: (1) local - dollar yearly volatility with simultaneous intervals,
(2) point estimates by exchange-rate multiple.

Only reads the stored result (ke.KE1) and the original ke8 functions.
DIGITAL_ROOT.
"""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
if not (DR / "engine8" / "ke8.py").is_file():
    print("Without the original engine, read the output in out/.")
    sys.exit(0)
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR",
                      str(HERE.parent / "_work" / "ch36" / "numba_cache"))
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
NAMES = {"KRW": "Won", "JPY": "Yen", "TWD": "Taiwan $", "SGD": "Singapore $"}

ke = json.loads((DR / "writing" / "values" / "results_values_plus.json")
                .read_text(encoding="utf-8"))["ke"]["KE1"]
X = K.panel1().to_numpy(float)

fig, ax = plt.subplots(1, 2, figsize=(6.4, 3.5))
ax[0].axhspan(-2, 2, color=GRAY, alpha=0.18, lw=0)
for i, cur in enumerate(K.CUR):
    r = ke[cur]
    ax[0].plot([i, i], [r["lo"] * 100, r["hi"] * 100], color=BLUE, lw=2)
    ax[0].plot(i, r["d"] * 100, "o", color=BLUE, ms=4)
ax[0].axhline(0, color=GRAY, lw=0.8)
ax[0].set_xticks(range(4))
ax[0].set_xticklabels([NAMES[c] for c in K.CUR], fontsize=8)
ax[0].set_title("Stored result and interval", fontsize=10.5)
ax[0].set_ylabel("Local − USD yearly volatility (pts)", fontsize=10)
ax[0].set_xlabel("Local currency")
ks = [0, 1, 2, 4, 8]
cols = [BLUE, RED, GREEN, OCHRE]
ax[1].axhspan(-2, 2, color=GRAY, alpha=0.18, lw=0)
for i, cur in enumerate(K.CUR):
    ys = []
    for k in ks:
        Y = X.copy()
        Y[:, 1:] = k * X[:, 1:]
        ys.append(K.vol_diff(Y)[i] * 100)
    ax[1].plot(ks, ys, "o-", color=cols[i], ms=3.5, label=NAMES[cur])
ax[1].set_xticks(ks)
ax[1].set_xlabel("Multiple of FX changes (1 = actual)", fontsize=10)
ax[1].set_title("Larger FX swings (points)", fontsize=10.5)
ax[1].legend(frameon=False, fontsize=8)
for a in ax:
    a.spines[["top", "right"]].set_visible(False)
fig.suptitle("Bitcoin volatility in local currency − in dollars",
             fontsize=13.5, fontweight="bold")
fig.tight_layout()
(HERE.parent / "figs").mkdir(exist_ok=True)
fig.savefig(HERE.parent / "figs" / "ch36_1.png")
print("saved ch36_1.png")
