"""Chapter 4 figures: (1) Sharpe difference by rule with the 5% interval and the
point estimates at other weights,
(2) the path of the bitcoin weight by rule on real data (target 5%, pre-trade).

(1) reads results_values_plus.json, (2) uses the engine data function run8.sample.
Environment: DIGITAL_ROOT, FONT_DIR (optional).
"""

import json
import os
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

FONT = os.environ.get("FONT_DIR", "")
for wt in ("400", "700"):
    f = os.path.join(FONT, f"font-{wt}.ttf")
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
plt.rcParams.update(
    {
        "font.family": ["Segoe UI", "DejaVu Sans"],
        "font.size": 11,
        "axes.titlesize": 13.5,
        "axes.titleweight": "bold",
        "axes.unicode_minus": False,
        "savefig.dpi": 200,
    }
)
BLUE, GRAY, RED, GREEN, OCHRE = (
    "#1f4e9c",
    "#6b7280",
    "#c0392b",
    "#2e8b57",
    "#b8860b",
)
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "figs"
)
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print("DIGITAL_ROOT is required.")
    sys.exit(0)
sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba_cache"),
)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
import run8 as R  # noqa: E402

with open(
    os.path.join(
        ROOT_ENV, "writing", "values", "results_values_plus.json"
    ),
    encoding="utf-8",
) as fh:
    r = json.load(fh)["r"]["Q4"]["S1_BTC"]
RULES = ["M", "A", "BAND25", "BAND50", "CAP150", "VOLT", "BH"]
LAB = [
    "monthly",
    "annual",
    "band ±25%",
    "band ±50%",
    "trim at 1.5x",
    "volatility limit",
    "buy and hold",
]
W = ["w1", "w2", "w3", "w5", "w7p5", "w10"]

fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.axvspan(-0.05, 0.05, color="#e5e7eb", zorder=0)
ax.axvline(0, color=GRAY, lw=0.8)
for i, rl in enumerate(RULES):
    y = len(RULES) - 1 - i
    z = r[f"{rl}_w5"]
    col = RED if z["hi"] < 0 else BLUE
    ax.plot(
        [max(z["lo"], -0.6), z["hi"]], [y, y], color=col, lw=2.4
    )
    ax.plot(z["d"], y, "o", color=col, ms=5)
    for w in W:
        ax.plot(
            r[f"{rl}_{w}"]["d"], y + 0.22, "|", color=GRAY, ms=7
        )
ax.set_yticks(range(len(RULES)))
ax.set_yticklabels(LAB[::-1])
ax.set_xlim(-0.6, 0.35)
ax.set_xlabel("annual Sharpe difference vs quarterly rebalancing")
ax.text(
    -0.58,
    -0.75,
    "buy-and-hold interval starts at −1.04 (cut off)",
    fontsize=8.5,
    color=GRAY,
)
ax.text(0.06, 6.35, "yardstick ±0.05", fontsize=8.5, color=GRAY)
ax.set_ylim(-1.0, 6.7)
ax.set_title(
    "5% weight interval (bar), six weights (ticks)", fontsize=12.5
)
fig.savefig(os.path.join(OUT, "ch04_1.png"), bbox_inches="tight")
plt.close(fig)

X, cal, idx = R.sample("S1_BTC")


def weights(rule, prm, wc=0.05, cc=0.002, tc=0.0002):
    te, tb = 0.6 * (1 - wc), 0.4 * (1 - wc)
    h = np.array([te, tb, wc]) * (1 - ((te + tb) * tc + wc * cc))
    pre = []
    for t in range(len(X)):
        h = h * (1 + X[t, [0, 1, 3]])
        V = h.sum()
        cw = h[2] / V
        m = cal[t]
        pre.append(cw)
        full = {"Q": m % 3 == 2, "A": m == 11, "BH": False}.get(
            rule
        )
        if rule == "BAND50":
            full = cw < 0.5 * wc or cw > 1.5 * wc
        if rule == "CAP150":
            full = m == 11
            if not full and cw > 1.5 * wc:
                ex = h[2] - wc * V
                a0 = h[0] / (h[0] + h[1])
                h = h + np.array([ex * a0, ex * (1 - a0), -ex])
        if full:
            h = np.array([te, tb, wc]) * V
    return np.array(pre)


fig, ax = plt.subplots(figsize=(6.4, 3.6))
for rl, nm, col, ls in (
    ("Q", "quarterly", BLUE, "-"),
    ("A", "annual", OCHRE, "-"),
    ("BAND50", "band ±50%", GREEN, "-"),
    ("CAP150", "trim at 1.5x", RED, "--"),
    ("BH", "buy and hold", GRAY, ":"),
):
    ax.plot(
        idx, weights(rl, 0) * 100, ls, color=col, lw=1.3, label=nm
    )
ax.axhline(5, color="black", lw=0.6)
ax.axhline(10, color="black", lw=0.6, ls=":")
ax.set_ylim(0, 45)
ax.set_ylabel("bitcoin weight before trading (%)")
ax.set_xlabel("month (2014-09~2026-06)")
ax.text(idx[2], 10.8, "2x target", fontsize=8.5)
ax.legend(fontsize=8.5, ncol=2, loc="center right", frameon=False)
ax.set_title(
    "Weight path by rule, target 5% (buy and hold cut off)",
    fontsize=12.5,
)
fig.savefig(os.path.join(OUT, "ch04_2.png"), bbox_inches="tight")
plt.close(fig)
print("Saved: ch04_1.png, ch04_2.png")
