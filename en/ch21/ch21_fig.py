"""Chapter 21 figures: (1) who decides what in seven systems (diagram
of the table in section 21.1), (2) three accounts by tax rate at
withdrawal, and the gross withdrawal rate."""
import sys
from pathlib import Path

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

FONT = Path(os.environ.get("FONT_DIR", ""))  # optional font folder
for w in ("400", "700"):
    if (FONT / f"font-{w}.ttf").exists():
        fm.fontManager.addfont(str(FONT / f"font-{w}.ttf"))
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11, "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = Path(__file__).resolve().parent.parent / "figs"

# ---------------------------------------------------------------- Figure 21-1
systems = ["US 401(k)", "US IRA", "Korea DC·IRP", "Chile AFP",
           "Mexico Afore", "Colombia, Peru", "Brazil closed"]
layers = ["Law or regulator\nfixes the list", "Plan or custodian\nsets the offer",
          "What the saver\nchooses", "Digital assets\n(texts read)"]
# cell values: (text, color)
cells = [
    [("tax law only", GRAY), ("plan menu", BLUE), ("funds on menu", GREEN), ("only if on menu", OCHRE)],
    [("tax law only", GRAY), ("custodian", BLUE), ("custodian's shelf", GREEN), ("no bar found", OCHRE)],
    [("decree list", BLUE), ("provider", GRAY), ("listed products", GREEN), ("not on the list", RED)],
    [("legal list", BLUE), ("AFP", GRAY), ("funds A to E", GREEN), ("not named", RED)],
    [("regulator regime", BLUE), ("Afore", GRAY), ("set by age", GRAY), ("not named", RED)],
    [("law, regulator", BLUE), ("manager", GRAY), ("fund type", GREEN), ("list not opened", GRAY)],
    [("Council resolution", BLUE), ("fund", GRAY), ("no choice", GRAY), ("barred 2025-03", RED)],
]
fig, ax = plt.subplots(figsize=(6.4, 4.6))
for i, row in enumerate(cells):
    for j, (t, c) in enumerate(row):
        ax.add_patch(plt.Rectangle((j + 0.04, -i - 0.92), 0.92, 0.84, color=c, alpha=0.16 if c == GRAY else 0.28, lw=0))
        ax.text(j + 0.5, -i - 0.5, t, ha="center", va="center", fontsize=8.4, color="#111")
for i, s in enumerate(systems):
    ax.text(-0.06, -i - 0.5, s, ha="right", va="center", fontsize=9.2, fontweight="bold")
for j, l in enumerate(layers):
    ax.text(j + 0.5, 0.12, l, ha="center", va="bottom", fontsize=8.8)
ax.set_xlim(-1.3, 4); ax.set_ylim(-7.1, 1.05); ax.axis("off")
ax.set_title("Figure 21-1 Who decides what, from rule to saver", pad=4)
fig.text(0.5, 0.01, "Diagram of the table in section 21.1 (as of 2026-10-10), not a result.", ha="center", fontsize=8.2, color=GRAY)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "ch21_1.png"); plt.close(fig)

# ---------------------------------------------------------------- Figure 21-9
ts = [x / 100 for x in range(0, 41)]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 3.3))
a1.plot([t * 100 for t in ts], [200 * (1 - t) for t in ts], color=BLUE, lw=2, label="Traditional (deferred)")
a1.plot([t * 100 for t in ts], [156 for _ in ts], color=GREEN, lw=2, ls="--", label="Roth-type (22% first)")
a1.plot([t * 100 for t in ts], [78 + 78 * (1 - 0.22) for _ in ts], color=GRAY, lw=1.6, ls=":", label="Taxable (22% on gain)")
a1.axvline(22, color=RED, lw=0.8); a1.text(2, 122, "22% when saving", color=RED, fontsize=8.4)
a1.set_xlabel("Tax rate at withdrawal (%)")
a1.set_ylabel("Spendable (from 100 pre-tax)")
a1.set_title("Value of three accounts", fontsize=11.5); a1.legend(fontsize=8, frameon=False, loc="upper right")
a2.plot([t * 100 for t in ts], [4 / (1 - t) for t in ts], color=BLUE, lw=2)
for t in (0.10, 0.22, 0.32):
    a2.scatter([t * 100], [4 / (1 - t)], color=OCHRE, zorder=3)
    a2.text(t * 100 + 1, 4 / (1 - t) - 0.25, f"{4 / (1 - t):.2f}%", fontsize=8.6)
a2.set_xlabel("Tax rate at withdrawal (%)")
a2.set_ylabel("Gross withdrawal rate (%)")
a2.set_title("Gross rate for 4% net", fontsize=11.5)
fig.suptitle("Figure 21-9 Arithmetic at a constant tax rate", fontsize=13.5, fontweight="bold")
fig.tight_layout()
fig.savefig(OUT / "ch21_2.png"); plt.close(fig)
print("saved", OUT / "ch21_1.png", OUT / "ch21_2.png")
