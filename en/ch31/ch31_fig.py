"""Chapter 31 figures: the arithmetic of three accounts (functions of
ch31_try.py) and the engine check (values of ch31_real_out.txt)."""
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch31_try as T  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

FIGS = os.path.join(HERE, "..", "figs")
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "figure.dpi": 200})
BLUE, GRAY, RED = "#1f4e9c", "#6b7280", "#c0392b"
GREEN, OCHRE = "#2e8b57", "#b8860b"

# Figure 1: double and half
labs = ["Trad.\n(22% out)", "Roth", "Taxable\n(15% on\ngain)",
        "Taxable\n+ loss\ndeduction"]
dbl = [T.traditional(2), T.roth(2), T.taxable(2),
       T.taxable(2, loss_credit=True)]
hlf = [T.traditional(0.5), T.roth(0.5), T.taxable(0.5),
       T.taxable(0.5, loss_credit=True)]
fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.8))
for ax, v, tt in ((axs[0], dbl, "Slice doubles"),
                  (axs[1], hlf, "Slice halves")):
    bars = ax.bar(range(4), v, color=[BLUE, GREEN, OCHRE, GRAY])
    for b, x in zip(bars, v):
        ax.text(b.get_x() + b.get_width() / 2, x + max(v) * 0.02,
                f"{x:.2f}".rstrip("0").rstrip("."),
                ha="center", fontsize=8.5)
    ax.set_xticks(range(4))
    ax.set_xticklabels(labs, fontsize=7.5)
    ax.set_title(tt, fontsize=11.5)
    ax.set_ylim(0, max(v) * 1.15)
    ax.spines[["top", "right"]].set_visible(False)
axs[0].set_ylabel("Spendable after tax (per 100 pre-tax)", fontsize=9.5)
fig.suptitle("What the same pre-tax 100 leaves in each account",
             fontsize=13, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch31_1.png"))
plt.close(fig)

# Figure 2: difference by multiple
gs = [0.25 + 0.05 * i for i in range(56)]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(gs, [T.roth(g) - T.roth(g) for g in gs], color=GREEN,
        label="Roth (the zero line)")
ax.plot(gs, [T.taxable(g) - T.roth(g) for g in gs], color=OCHRE,
        label="Taxable (no loss deduction)")
ax.plot(gs, [T.taxable(g, loss_credit=True) - T.roth(g) for g in gs],
        color=GRAY, ls="--", label="Taxable (15% loss deduction)")
for t, c in ((0.12, BLUE), (0.32, RED)):
    ax.plot(gs, [T.traditional(g, t) - T.roth(g) for g in gs], color=c,
            label=f"Traditional ({t:.0%} out)")
ax.axvline(1, color=GRAY, lw=0.7)
ax.set_xlabel("Multiple of the slice g (1 = unchanged)")
ax.set_ylabel("Difference from Roth")
ax.set_title("Which account is better depends on g and the rate",
             fontsize=12)
ax.legend(frameon=False, fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch31_2.png"))
plt.close(fig)

# Figure 3: engine check (reads ch31_real_out.txt)
txt = open(os.path.join(HERE, "ch31_real_out.txt"),
           encoding="utf-8").read()
blocks = txt.split("\nBitcoin ")[1:]
names = ["Traditional\n0% out", "Traditional\n12% out",
         "Traditional\n22% out", "Traditional\n32% out", "Roth"]
vals = []
for b in blocks:
    vals.append([float(x) for x in
                 re.findall(r"\s([\d.]+)%\s+[\d.]+\n", b)][:5])
fig, ax = plt.subplots(figsize=(6.4, 3.6))
x = range(5)
ax.bar([i - 0.2 for i in x], vals[0], 0.4, color=GRAY,
       label="Bitcoin 0%")
ax.bar([i + 0.2 for i in x], vals[1], 0.4, color=BLUE,
       label="Bitcoin 5%")
for i in x:
    ax.text(i - 0.2, vals[0][i] + 0.6, f"{vals[0][i]:.1f}",
            ha="center", fontsize=7.5, color=GRAY)
    ax.text(i + 0.2, vals[1][i] + 0.6, f"{vals[1][i]:.1f}",
            ha="center", fontsize=7.5, color=BLUE)
ax.set_xticks(list(x))
ax.set_xticklabels(names, fontsize=8)
ax.set_ylabel("Share with a shortfall (%)")
ax.set_xlabel("Account and withdrawal tax rate")
ax.set_title("Traditional and Roth in the engine (E, 20,000 lives)",
             fontsize=12)
ax.legend(frameon=False, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch31_3.png"))
plt.close(fig)
print("Saved 3 figures: ch31_1.png ch31_2.png ch31_3.png", vals)
