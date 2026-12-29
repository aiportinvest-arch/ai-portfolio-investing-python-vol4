"""Chapter 7 figures: depeg grid heat map and the 12-month T-bill return. Needs DIGITAL_ROOT."""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"),
)
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "DIGITAL_ROOT (the book8_digital_asset folder) is not set. Without the engine, read the saved output in out/."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
FIGS = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "figs",
)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
import numpy as np  # noqa: E402
import run8 as R  # noqa: E402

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

X, _, dt = R.sample("S1_BTC")
tb12 = float(np.prod(1 + X[-12:, 2]) - 1)
PS = (0.005, 0.02, 0.05)
LS = (0.03, 0.10, 0.30, 0.90)
M = np.array([[p * L for L in LS] for p in PS])

# Figure 7-1: heat map of the grid
fig, ax = plt.subplots(figsize=(6.4, 3.6))
cm = LinearSegmentedColormap.from_list("b", ["#eef2fa", BLUE])
ax.imshow(M / tb12, cmap=cm, vmin=0, vmax=1.2, aspect="auto")
for i in range(3):
    for j in range(4):
        v = M[i, j]
        ax.text(
            j,
            i,
            f"{v:.3%}\n({v / tb12:.0%} of T-bill)",
            ha="center",
            va="center",
            fontsize=9.5,
            color="white" if v / tb12 > 0.6 else "#1a1a1a",
            fontweight="bold" if v > tb12 else "normal",
        )
ax.set_xticks(range(4), [f"{L:.0%}" for L in LS])
ax.set_yticks(range(3), [f"{p:.1%}" for p in PS])
ax.set_xlabel("Loss if the peg breaks, L")
ax.set_ylabel(
    "Chance of a\nbreak in a\nyear, p",
    rotation=0,
    labelpad=36,
    va="center",
)
ax.set_title(
    f"Expected yearly loss p × L\n(12-month T-bill {tb12:.2%})"
)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch07_1.png"))
plt.close(fig)

# Figure 7-4: 12-month T-bill return (1995 on) and grid cell levels
p = R.panel()
roll = (
    (1 + p["TBILL"]).rolling(12).apply(np.prod, raw=True) - 1
).loc["1995-01":"2026-06"]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.axvspan(
    np.datetime64("2014-09-01"),
    np.datetime64("2026-06-30"),
    color="#f1f3f7",
    zorder=0,
)
ax.plot(
    roll.index,
    roll.values * 100,
    color=BLUE,
    lw=1.6,
    label="12-month T-bill return",
)
for g, c, lab in (
    (0.045, RED, "Worst cell 4.5%"),
    (0.018, OCHRE, "p 2%, L 90% cell 1.8%"),
    (0.002, GREEN, "p 2%, L 10% cell 0.2%"),
):
    ax.axhline(g * 100, color=c, ls="--", lw=1.1, label=lab)
ax.text(
    np.datetime64("2015-03-01"),
    6.3,
    "Bitcoin sample period",
    color=GRAY,
    fontsize=9.5,
)
ax.set_ylabel("%", rotation=0, labelpad=10)
ax.set_xlabel("Month-end")
ax.set_ylim(0, 9.8)
ax.set_title("12-month T-bill return against grid cells")
ax.legend(loc="upper center", ncol=2, fontsize=8.5, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch07_2.png"))
plt.close(fig)
print("Saved: ch07_1.png, ch07_2.png")
