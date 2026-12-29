"""Chapter 19 figures from the stored V9_believe.json and V10/*.json.

  DIGITAL_ROOT = the book8_digital_asset folder
Figures are saved to ../figs/. No new numbers are computed.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.environ.get("DIGITAL_ROOT", "")
RES = os.path.join(ROOT, "results8")
if not ROOT or not os.path.isdir(RES):
    print("DIGITAL_ROOT (book8_digital_asset folder) was not found.")
    print("Without the original engine, read the saved output.")
    sys.exit(0)
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")


def J(*p):
    with open(os.path.join(RES, *p), encoding="utf-8") as f:
        return json.load(f)


V9 = J("main_c", "V9_believe.json")
G = [0.5, 0.66, 1, 1.05, 1.5, 1.67, 2, 2.35, 3, 3.3, 4, 4.57, 5, 6.33, 6.5, 8, 10]


def gt(g):
    return "g" + f"{g:g}".replace(".", "p")


# Figure 1: break-even excess return and observed value
fig, ax = plt.subplots(figsize=(6.4, 3.8))
lo, hi, ob = V9["gap_boot_lo"] * 100, V9["gap_boot_hi"] * 100, V9["observed_gap"] * 100
ax.axhspan(lo, hi, color=BLUE, alpha=0.10, lw=0)
ax.axhline(ob, color=BLUE, lw=1.4)
ax.text(10, ob + 2, f"observed excess {ob:.1f} pts", ha="right", fontsize=9, color=BLUE)
ax.text(0.5, hi - 6, f"bootstrap 95% range {lo:.1f} to {hi:.1f}", ha="left", fontsize=8.5,
        color=BLUE)
for k, lab, col in (("rho0", "corr. 0", GREEN), ("sample", f"sample corr. {V9['rho']:.2f}", OCHRE),
                    ("rho0p6", "corr. 0.6", RED)):
    ax.plot(G, [V9["rows"][gt(g)][k]["required_gap"] * 100 for g in G], "o-", ms=3,
            color=col, label=lab)
ax.axhline(0, color=GRAY, lw=0.8)
ax.set_xlabel("Risk aversion")
ax.set_ylabel("Yearly excess return (points)")
ax.set_ylim(-12, 115)
ax.set_title("Break-even excess of the first slice vs observed")
ax.legend(fontsize=9, loc="center left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch19_1.png"), dpi=200)
plt.close(fig)

# Figure 2: joint intervals of the 18 V10 cells
fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.8), sharey=True)
AS = (("btc", "Bitcoin", BLUE), ("small", "Small-cap tilt", OCHRE),
      ("value", "Value tilt", GREEN))
for ax, w in zip(axs, ("w5", "w10")):
    for k, (a, lab, col) in enumerate(AS):
        for i, g in enumerate(("g2", "g4", "g8")):
            r = J("main_c", "V10", f"{a}_{g}_{w}.json")
            x = i + (k - 1) * 0.22
            ax.vlines(x, r["lo"] * 100, r["hi"] * 100, color=col, lw=2)
            ax.scatter(x, r["d"] * 100, color="white", edgecolor=col, s=26, zorder=3,
                       label=lab if i == 0 else None)
    ax.axhspan(-0.25, 0.25, color=GRAY, alpha=0.3, lw=0)
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.set_xticks(range(3))
    ax.set_xticklabels(["risk av. 2", "4", "8"])
    ax.set_title(f"weight {w[1:]}%", fontsize=11)
axs[0].set_ylabel("CE gain over 60/40 (points a year)")
axs[0].legend(fontsize=8.5, loc="lower left")
fig.suptitle("Bitcoin and two equity tilts: 95% joint intervals", fontsize=13.5,
             fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch19_2.png"), dpi=200)
plt.close(fig)
print("Saved 2 figures: ch19_1.png, ch19_2.png")
