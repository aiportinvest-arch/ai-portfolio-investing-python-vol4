"""Chapter 24 figure: chance of running out by withdrawal tax rate
(0 to 40%), read from ch24_real_out.txt and ch24_sens_out.txt."""
import os
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402

FONT = Path(os.environ.get("FONT_DIR", ""))  # optional font folder
for w in ("400", "700"):
    if (FONT / f"font-{w}.ttf").exists():
        fm.fontManager.addfont(str(FONT / f"font-{w}.ttf"))
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10,
                     "axes.titlesize": 11.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figs"

ruin = {}
for line in (HERE / "ch24_real_out.txt").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\s+(history|equal_mean)\s+([\d.]+)%\s+([\d. ]+?)\s+median", line)
    if m:
        v = [float(x) for x in m.group(3).split()]
        ruin[(m.group(1), float(m.group(2)))] = dict(zip((0, 10, 22, 32), v))
for line in (HERE / "ch24_sens_out.txt").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\s+([\d. ]+?)\s+(history|equal_mean) (\d+)%$", line)
    if m:
        v = [float(x) for x in m.group(1).split()]
        ruin[(m.group(2), float(m.group(3)))].update(zip((5, 15, 25, 30, 35, 40), v))

fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.2), sharey=True)
STY = {0.0: ("#6b7280", "-"), 5.0: ("#9db4d9", "-"), 10.0: ("#4f7cc0", "-"),
       15.0: ("#1f4e9c", "-")}
for ax, s, ttl in ((axes[0], "history", "Keeps its past extra return"),
                   (axes[1], "equal_mean", "Earns what stocks earn")):
    for w, (c, ls) in STY.items():
        d = ruin[(s, w)]
        xs = sorted(d)
        ax.plot(xs, [d[x] for x in xs], color=c, ls=ls, lw=2 if w else 1.6,
                marker="o", ms=2.5, label="no bitcoin" if w == 0 else f"{w:g}%")
    ax.axvline(22, color="#c0392b", ls=":", lw=1)
    ax.set_title(ttl)
    ax.set_xlabel("Tax on withdrawals (%)")
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("Chance of running out in 60 years (%)")
axes[0].legend(fontsize=8, frameon=False, loc="upper left")
fig.suptitle("Figure 24-11 Withdrawal tax and running out\n(real data, 20,000 lives)", fontsize=11.5,
             fontweight="bold")
fig.tight_layout()
fig.savefig(OUT / "ch24_1.png")
print("saved", len(ruin))
