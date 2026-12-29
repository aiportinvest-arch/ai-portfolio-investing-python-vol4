"""Chapter 9 figures: (1) distribution of the D2 and D4 ratios,
(2) 5th percentile by annual failure probability. Real data (S1_BTC)
through desc8._q9_path."""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"),
)
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "Without the original engine, read the saved output. (Set"
        " DIGITAL_ROOT to the book8_digital_asset folder.)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from ch09_real import run_q9  # noqa: E402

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

W, U, _, _ = run_q9()
fig, ax = plt.subplots(figsize=(6.4, 3.9))
bins = np.linspace(0.78, 1.005, 91)
for k, c, lab in (
    ("D2", BLUE, "D2: 0.5% a year, total loss"),
    ("D4", RED, "D4: 2% a year, total loss"),
):
    r = W[k] / W["E1"]
    ax.hist(r, bins=bins, color=c, alpha=0.55, label=lab)
    ax.axvline(np.quantile(r, 0.05), color=c, ls="--", lw=1.2)
ax.set_yscale("log")
ax.set_title("Ten-year wealth relative to the ETF (E1)")
ax.set_xlabel(
    "Portfolio wealth ÷ E1 wealth (dashed = 5th percentile)"
)
ax.set_ylabel("Number of paths (log scale)")
ax.legend(frameon=False, fontsize=9.5, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch09_1.png"))
plt.close(fig)

pfs = [0.0, 0.0025, 0.005, 0.01, 0.02, 0.03, 0.05]
res = {0.5: [], 1.0: []}
for pf in pfs:
    sc = {
        "E1": (0.0025, 0.0002, 0.0, 0.0),
        "A": (0.0, 0.005, pf, 0.5),
        "B": (0.0, 0.005, pf, 1.0),
    }
    Wx, _, _, _ = run_q9(scen=sc)
    res[0.5].append(np.quantile(Wx["A"] / Wx["E1"], 0.05))
    res[1.0].append(np.quantile(Wx["B"] / Wx["E1"], 0.05))
fig, ax = plt.subplots(figsize=(6.4, 3.7))
x = [p * 100 for p in pfs]
ax.plot(x, res[0.5], "o-", color=OCHRE, label="50% loss on failure")
ax.plot(x, res[1.0], "o-", color=RED, label="100% loss on failure")
ax.axhline(1.0, color=GRAY, lw=0.8)
ax.set_title("5th percentile ratio by failure chance (vs. E1)")
ax.set_xlabel("Annual custody-failure chance, direct holding (%)")
ax.set_ylabel("5th percentile ratio")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch09_2.png"))
plt.close(fig)
for lf in (0.5, 1.0):
    print(lf, [round(v, 4) for v in res[lf]])
