"""Chapter 25 figures: 25-4 the five weight paths (vh8.PATHS), 25-5
retirement wealth and the fall before retirement by path (stored
X_vh.json).

Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch25_fig.py
Output: figs/ch25_1.png, figs/ch25_2.png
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
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import vh8 as H  # noqa: E402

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

t = np.arange(720)
fig, ax = plt.subplots(figsize=(6.4, 4.4))
sty = {
    "fixed0": (GRAY, "-", "no bitcoin"),
    "fixed5": (GREEN, "-", "5% held"),
    "fixed10": (BLUE, "-", "10% held"),
    "glide5": (OCHRE, "--", "5%→0 (from year 20)"),
    "glide10": (RED, "--", "10%→0 (from year 20)"),
}
for pn, (c, ls, lab) in sty.items():
    ax.plot(
        t / 12.0,
        100 * np.asarray(H.PATHS[pn](t), float),
        color=c,
        ls=ls,
        lw=2,
        label=lab,
    )
ax.axvline(30, color="#999", lw=1)
ax.text(30.4, 10.6, "retirement", color="#555", fontsize=10)
ax.set_title("Target bitcoin weight over sixty years")
ax.set_xlabel("years since saving began")
ax.set_ylabel("bitcoin weight (%)")
ax.set_ylim(-0.5, 12)
ax.legend(
    fontsize=9,
    loc="upper center",
    bbox_to_anchor=(0.5, -0.2),
    ncol=3,
    frameon=False,
)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch25_1.png"), dpi=200)
plt.close(fig)

with open(
    os.path.join(ROOT_ENV, "results8", "main_x", "X_vh.json"),
    encoding="utf-8",
) as f:
    P = json.load(f)["paths"]
order = ["fixed0", "glide5", "fixed5", "glide10", "fixed10"]
labs = ["none", "5%→0", "5% held", "10%→0", "10% held"]
fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.6))
x = np.arange(len(order))
wd = 0.38
beliefs = (
    ("history", BLUE, "keeps past extra"),
    ("equal_mean", OCHRE, "earns like stocks"),
)
for i, (sn, c, nm) in enumerate(beliefs):
    med = [P[sn][p]["w360_med"] for p in order]
    axs[0].bar(x + (i - 0.5) * wd, med, wd, color=c, label=nm)
    axs[1].bar(
        x + (i - 0.5) * wd,
        [100 * P[sn][p]["dd_gt30"] for p in order],
        wd,
        color=c,
    )
axs[0].set_title("Median wealth at retirement", fontsize=12)
axs[0].set_ylabel("years of contributions")
axs[1].set_title("Fall above 30%, last 5 years", fontsize=12)
axs[1].set_ylabel("share of lives (%)")
for a in axs:
    a.set_xticks(x)
    a.set_xticklabels(labs, rotation=35, fontsize=9)
    a.set_xlabel("weight path")
axs[0].legend(fontsize=8.5, frameon=False)
fig.suptitle(
    "Wealth and late fall by path (20,000 lives)",
    fontsize=13.5,
    fontweight="bold",
)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch25_2.png"), dpi=200)
plt.close(fig)
print("saved ch25_1.png, ch25_2.png")
