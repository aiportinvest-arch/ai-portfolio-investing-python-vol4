"""Chapter 34 figure: steady-income share and lives with a shortfall.
Reads _work/ch34/sens.json left by ch34_sens.py."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
HERE = Path(__file__).resolve().parent
res = json.loads((HERE.parent / "_work" / "ch34" / "sens.json")
                 .read_text(encoding="utf-8"))["res"]

fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.6), sharey=True)
lines = [("A_equal_w0", "No bitcoin", GRAY, "-"),
         ("A_below_w5", "5%, earns less than stocks", RED, "-"),
         ("A_equal_w5", "5%, earns what stocks earn", OCHRE, "-"),
         ("A_history_w5", "5%, history as it was", BLUE, "-")]
for ax, e, ttl in ((axes[0], "A", "A: 30 years saving + 30 drawing"),
                   (axes[1], "B", "B: same wealth of 80")):
    for key, lab, col, ls in lines:
        row = res[key.replace("A_", e + "_")]
        ax.plot([x["I"] * 100 for x in row], [x["p_short"] * 100 for x in row], ls,
                marker="o", ms=3.5, color=col, label=lab)
    ax.set_title(ttl, fontsize=10.5)
    ax.set_xlabel("Income share of living cost (%)", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    for x in (50, 80):
        ax.axvline(x, color=GRAY, lw=0.8, ls=":")
axes[0].set_ylabel("Lives with a shortfall (%)")
axes[1].legend(frameon=False, fontsize=8.5)
fig.suptitle("Steady income and unfunded living cost (tax 22%, fixed draw)",
             fontsize=12.5, fontweight="bold")
fig.tight_layout()
(HERE.parent / "figs").mkdir(exist_ok=True)
fig.savefig(HERE.parent / "figs" / "ch34_1.png")
plt.close(fig)
print("saved ch34_1.png")
