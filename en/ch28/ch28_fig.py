"""Chapter 28 figures: 28-7 lives with a shortfall under the six
generators (no tax), 28-8 median wealth at retirement without bitcoin
by generator. Draws the stored X_vj.json (gen) values.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch28_fig.py
"""

import json
import os
import sys

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print("DIGITAL_ROOT (book8_digital_asset folder) is not set.")
    print("Without the original engine, read the saved output.")
    sys.exit(0)

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams.update(
    {
        "font.family": ["Segoe UI", "DejaVu Sans"],
        "font.size": 11,
        "axes.titlesize": 13.5,
        "axes.titleweight": "bold",
        "axes.unicode_minus": False,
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
with open(
    os.path.join(ROOT_ENV, "results8", "main_x", "X_vj.json"),
    encoding="utf-8",
) as f:
    G = json.load(f)["gen"]

GENS = [
    ("block1", "block 1"),
    ("block3", "block 3"),
    ("block6", "block 6"),
    ("block12", "block 12"),
    ("first_half", "first half"),
    ("second_half", "second half"),
]
CASES = [
    ("equal", "w0", "no bitcoin", GRAY),
    ("equal", "w5", "5%, like stocks", OCHRE),
    ("history", "w5", "5%, past extra", BLUE),
]
fig, ax = plt.subplots(figsize=(6.4, 4.0))
x = np.arange(len(GENS))
for j, (lv, wt, nm, c) in enumerate(CASES):
    v = [100 * G[g][lv][wt]["t0"]["p_short"] for g, _ in GENS]
    ax.bar(x + (j - 1) * 0.27, v, 0.27, color=c, label=nm)
    for xi, vi in zip(x, v):
        ax.text(
            xi + (j - 1) * 0.27,
            vi + 0.8,
            f"{vi:.1f}",
            ha="center",
            fontsize=7.5,
            color=c,
        )
ax.axvline(3.5, color="black", lw=0.8, ls=":")
ax.set_xticks(x)
ax.set_xticklabels([n for _, n in GENS], fontsize=9.5)
ax.set_xlabel("generator (mean block in months / months used)")
ax.set_ylabel("lives with a shortfall (%)")
ax.set_title("Shortfall share when the generator changes")
ax.legend(fontsize=9, frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch28_1.png"), dpi=200)
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 3.3))
v = [G[g]["equal"]["w0"]["t0"]["w360_med"] for g, _ in GENS]
p = [G[g]["equal"]["w0"]["t0"]["w360_p10"] for g, _ in GENS]
ax.bar(x - 0.2, v, 0.4, color=GRAY, label="median")
ax.bar(x + 0.2, p, 0.4, color=RED, label="worst tenth")
for xi, a, b in zip(x, v, p):
    ax.text(
        xi - 0.2,
        a + 1.5,
        f"{a:.1f}",
        ha="center",
        fontsize=8,
        color=GRAY,
    )
    ax.text(
        xi + 0.2,
        b + 1.5,
        f"{b:.1f}",
        ha="center",
        fontsize=8,
        color=RED,
    )
ax.axvline(3.5, color="black", lw=0.8, ls=":")
ax.set_xticks(x)
ax.set_xticklabels([n for _, n in GENS], fontsize=9.5)
ax.set_ylabel("years of contributions")
ax.set_title("Wealth at retirement without bitcoin")
ax.set_ylim(0, 125)
ax.legend(fontsize=9, frameon=False, loc="upper left", ncol=2)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch28_2.png"), dpi=200)
plt.close(fig)
print("saved ch28_1.png, ch28_2.png")
