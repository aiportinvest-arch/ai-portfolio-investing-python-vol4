"""Chapter 18 figures, drawn from the stored results.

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


V8 = J("main_c", "V8_retire.json")
XA = J("main_x", "X_accounts.json")
WK = ["w0", "w1", "w2", "w3", "w5", "w7p5", "w10", "w15"]
WX = [0, 1, 2, 3, 5, 7.5, 10, 15]
BEL = {"history": "Keeps past extra return", "equal_mean": "Earns what stocks earn"}

# Figure 1: two beliefs x four tax rates, ruin by weight
fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.6), sharey=True)
TAX = (("t0", "no tax", BLUE), ("t10", "10%", GREEN),
       ("t22", "22%", OCHRE), ("t32", "32%", RED))
for ax, s in zip(axs, BEL):
    for t, lab, col in TAX:
        ax.plot(WX, [XA[s][k]["ruin_" + t] * 100 for k in WK], "o-", ms=3.5,
                color=col, lw=1.4, label=lab)
    ax.set_title(BEL[s], fontsize=11)
    ax.set_xlabel("Bitcoin weight (%)")
    ax.grid(alpha=0.3)
axs[0].set_ylabel("Chance of running out within 60 years (%)")
axs[0].legend(fontsize=8.5, loc="upper right", title="withdrawal tax", title_fontsize=8.5)
fig.suptitle("Chance of running out by weight, belief and tax", fontsize=13.5, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch18_1.png"), dpi=200)
plt.close(fig)

# Figure 2: wealth at retirement (median, 10th percentile)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for s, col in (("history", BLUE), ("equal_mean", OCHRE)):
    ax.plot(WX, [V8[s][k]["w360_med"] for k in WK], "o-", color=col, ms=4,
            label=BEL[s] + ": median")
    ax.plot(WX, [V8[s][k]["w360_p10"] for k in WK], "s--", color=col, ms=3.5,
            label=BEL[s] + ": 10th pct")
ax.axhline(30, color=GRAY, lw=0.9, ls=":")
ax.text(0.3, 31.5, "total paid in: 30", ha="left", fontsize=9, color=GRAY)
ax.set_yscale("log")
ax.set_yticks([30, 50, 100, 200, 400])
ax.set_yticklabels(["30", "50", "100", "200", "400"])
ax.set_xlabel("Bitcoin weight (%)")
ax.set_ylabel("Wealth at retirement (yearly saving = 1)")
ax.set_title("Wealth at retirement after 30 years")
ax.legend(fontsize=8.5, loc="upper left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch18_2.png"), dpi=200)
plt.close(fig)

# Figure 3: chance the fall in the last 5 years exceeds 30%
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for s, col in (("history", BLUE), ("equal_mean", OCHRE)):
    ax.plot(WX, [V8[s][k]["dd_gt30"] * 100 for k in WK], "o-", color=col,
            label=BEL[s])
ax.set_xlabel("Bitcoin weight (%)")
ax.set_ylabel("Probability (%)")
ax.set_title("Chance of a fall over 30% in the last 60 months")
ax.legend(fontsize=9, loc="upper left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch18_3.png"), dpi=200)
plt.close(fig)
print("Saved 3 figures: ch18_1.png, ch18_2.png, ch18_3.png")
